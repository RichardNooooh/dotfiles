-- Shared dashboard runner; startup owns the once-per-boot attempt guard.
local M = {}

local WORKSPACE_SLOT, SECONDARY_OUTPUT, DEADLINE_MS = 1, "HDMI-A-1", 60000

-- Share the monitor-local target with the app placement rules in hyprland.lua.
function M.workspace(hl, o)
  local monitor = hl.get_monitor(SECONDARY_OUTPUT)
  if not monitor then return nil end
  return tostring(o.workspaces.workspace_id(monitor, WORKSPACE_SLOT)), monitor
end

local function consume_boot(home)
  local source = io.open("/proc/sys/kernel/random/boot_id", "r")
  if not source then return false end
  local id = source:read("*l")
  source:close()
  if not id then return false end

  local directory = home .. "/.local/state/hypr"
  local path = directory .. "/boot-dashboard-boot-id"
  local old = io.open(path, "r")
  if old then
    local previous = old:read("*l")
    old:close()
    if previous == id then return false end
  end
  os.execute("mkdir -p " .. string.format("%q", directory))
  local marker = io.open(path, "w")
  if not marker then return false end
  marker:write(id, "\n")
  marker:close()
  return true
end

local function address(window)
  return window and window.address
end

local function is_youtube(window)
  return window.mapped and window.class == "brave-youtube.com__-Default"
end
local function is_discord(window)
  local title = window.initial_title or ""
  return window.mapped and window.class == "discord" and
    (title == "Discord" or title:match(" %- Discord$") ~= nil)
end
local function is_discord_owned(window)
  return window.mapped and window.class == "discord"
end
local function is_discord_startup(window)
  return is_discord_owned(window) and not is_discord(window)
end
local function is_btop(window)
  return window.mapped and window.class == "org.omarchy.btop"
end

local active_run

-- A request ID is an opaque, caller-generated filename component. Each ID is
-- single-use; never overwrite an earlier result or an active request's status.
local function status_path(id)
  if type(id) ~= "string" or #id == 0 or #id > 100 or not id:match("^[%w_-]+$") then return nil end
  local runtime = os.getenv("XDG_RUNTIME_DIR")
  if not runtime or runtime:sub(1, 1) ~= "/" then return nil end
  return runtime .. "/hypr-dashboard-" .. id .. ".status"
end

function M.new(api)
  local hl, o = api.hl, api.o
  local workspace
  local state = { ids = {}, seen = {}, launched = {}, subscriptions = {}, deferred = {}, busy = false, done = false }

  local function windows()
    return hl.get_workspace_windows(workspace) or {}
  end

  local function by_address(id)
    if not id then return nil end
    for _, window in ipairs(windows()) do
      if window.mapped and window.address == id then return window end
    end
  end

  local function find(match)
    for _, window in ipairs(windows()) do
      if match(window) then return window end
    end
  end

  local function reconcile()
    -- Keep identities only as addresses.  Lua userdata can expire after close.
    local youtube, discord, btop = by_address(state.ids.youtube), by_address(state.ids.discord), by_address(state.ids.btop)
    if not youtube and not state.seen.youtube then youtube = find(is_youtube) end
    if not discord and not state.seen.discord then discord = find(is_discord) end
    if not btop and not state.seen.btop then btop = find(is_btop) end
    if youtube then state.seen.youtube = true end
    if discord then state.seen.discord = true end
    if btop then state.seen.btop = true end
    state.ids.youtube, state.ids.discord, state.ids.btop = address(youtube), address(discord), address(btop)
    return youtube, discord, btop
  end

  local function notify(message)
    hl.exec_cmd(o.notify(message))
  end

  local function dashboard_transient(window)
    return is_youtube(window) or is_discord_owned(window) or is_btop(window)
  end

  local function save_context(window, monitor)
    local lg = hl.get_monitor(SECONDARY_OUTPUT)
    local lg_workspace = lg and lg.active_workspace and lg.active_workspace.name
    -- Our dashboard focus changes what the LG displays.  Do not mistake
    -- that internal side effect for a user request and lose the saved LG
    -- workspace while capturing a later genuine Dell-side focus change.
    if state.restore and lg_workspace == workspace and state.restore.lg_workspace and state.restore.lg_workspace ~= workspace then
      lg_workspace = state.restore.lg_workspace
    end
    state.restore = {
      window = address(window),
      monitor = monitor and monitor.name,
      workspace = (window and window.workspace and window.workspace.name) or
        (monitor and monitor.active_workspace and monitor.active_workspace.name),
      lg_workspace = lg_workspace,
    }
  end

  local function capture_context()
    local active = hl.get_active_window()
    if active and not dashboard_transient(active) then
      save_context(active, active.monitor or hl.get_active_monitor())
      return
    end

    if active then
      -- A splash/updater is dashboard-owned.  It must never replace a saved
      -- user context; use last only for the initial fallback if it is real.
      local last = hl.get_last_window()
      if not state.restore and last and not dashboard_transient(last) then
        save_context(last, last.monitor or hl.get_active_monitor())
      end
      return
    end

    local monitor = hl.get_active_monitor()
    local active_workspace = monitor and monitor.active_workspace and monitor.active_workspace.name
    -- An empty non-dashboard workspace is genuine user context.  Once our
    -- own dashboard focus has begun, a nil active window there is not.
    if not state.restore or active_workspace ~= workspace then
      save_context(nil, monitor)
    end
  end

  local function focus(window)
    capture_context()
    hl.dispatch(hl.dsp.focus({ workspace = workspace }))
    hl.dispatch(hl.dsp.focus({ window = "address:" .. window.address }))
  end

  local function restore_context()
    local restore = state.restore
    if not restore then return end
    -- The dashboard can replace the LG's displayed workspace even though the
    -- user was focused elsewhere, so restore it before returning user focus.
    if restore.lg_workspace and restore.lg_workspace ~= workspace then
      hl.dispatch(hl.dsp.focus({ monitor = SECONDARY_OUTPUT }))
      hl.dispatch(hl.dsp.focus({ workspace = restore.lg_workspace }))
    end
    if restore.monitor then hl.dispatch(hl.dsp.focus({ monitor = restore.monitor })) end
    local current = restore.window and hl.get_window("address:" .. restore.window)
    if current and current.mapped and current.address == restore.window then
      hl.dispatch(hl.dsp.focus({ window = "address:" .. current.address }))
    elseif restore.workspace then
      hl.dispatch(hl.dsp.focus({ workspace = restore.workspace }))
    end
  end

  local function clear_preselect()
    -- Any unsupported direction resets dwindle's pending preselection.
    hl.dispatch(hl.dsp.layout("preselect none"))
  end

  local function cancel_callbacks()
    if state.deadline then pcall(function() state.deadline:set_enabled(false) end) end
    for _, timer in ipairs(state.deferred) do pcall(function() timer:set_enabled(false) end) end
    for _, subscription in ipairs(state.subscriptions) do pcall(function() subscription:remove() end) end
  end

  local function finish(result, message)
    if state.done then return end
    state.done = true
    -- A dispatcher error must not leave the deadline or event handlers alive.
    pcall(clear_preselect)
    pcall(cancel_callbacks)
    pcall(restore_context)
    if active_run == state then active_run = nil end
    if state.report then pcall(state.report, result, message or "") end
    if message then pcall(notify, message) end
  end

  local function blocked_by_unrelated()
    for _, window in ipairs(windows()) do
      local id = window.address
      if window.mapped and id ~= state.ids.youtube and id ~= state.ids.discord and id ~= state.ids.btop and not is_discord_owned(window) then
        return window
      end
    end
  end

  local function unrelated_message(window)
    local class = window.class or "<none>"
    local title = window.initial_title or window.title or "<none>"
    return "Boot dashboard left LG workspace 1 unchanged because another window is present " ..
      "(class=" .. tostring(class) .. ", title=" .. tostring(title) .. ")."
  end

  local function component(value, key, index)
    return type(value) == "table" and (value[key] or value[index] or 0) or 0
  end

  local function stack_ratios(top)
    local gaps = hl.get_config("general:gaps_in")
    local gap_top, gap_bottom = component(gaps, "top", 1), component(gaps, "bottom", 3)
    local visible_top = component(top.size, "y", 2)
    if visible_top <= 0 then return 1, 2 / 3 end
    local total, visible = 2 * (visible_top + gap_bottom), 0
    visible = (total - 2 * gap_top - 2 * gap_bottom) / 3
    if visible <= 0 then return 1, 2 / 3 end
    return 2 * (visible + gap_top + gap_bottom) / (2 * visible + 2 * gap_top + gap_bottom),
      2 * (visible + gap_bottom) / total
  end

  local function layout(message)
    hl.dispatch(hl.dsp.layout(message))
  end

  local function launch(name, command)
    if state.launched[name] then return end
    state.launched[name] = true
    hl.exec_cmd(command)
  end

  local function arrange_partial()
    local youtube, discord, btop = reconcile()
    if blocked_by_unrelated() or find(is_discord_startup) then return false end
    if youtube and discord and btop then
      local bottom, root = stack_ratios(youtube)
      focus(discord); layout("splitratio " .. bottom .. " exact")
      focus(youtube); layout("splitratio " .. root .. " exact")
    elseif youtube and discord then
      focus(youtube); layout("splitratio 1 exact")
    end
    return true
  end

  local function tiled_problem()
    local youtube, discord, btop = reconcile()
    for _, item in ipairs({ {"YouTube", youtube}, {"Discord", discord}, {"btop", btop} }) do
      if not item[2] then return item[1] .. " window is absent." end
      if item[2].floating ~= false then return item[1] .. " window is floating or its tiling state is unknown." end
    end
  end

  local advance
  local function defer_advance()
    local timer
    timer = hl.timer(function()
      local ok = pcall(function() timer:set_enabled(false); advance() end)
      if not ok then finish("failure", "Dashboard callback failed.") end
    end, { timeout = 1, type = "oneshot" })
    table.insert(state.deferred, timer)
  end

  advance = function()
    if state.done or state.busy then return end
    state.busy = true
    local ok, err = xpcall(function()
      local youtube, discord, btop = reconcile()
      if state.report then pcall(state.report, "running", "Checking dashboard windows.") end
      -- Never alter a tree containing an unrelated mapped window.  Discord's
      -- own startup windows are tolerated while its main window is pending.
      local unrelated = blocked_by_unrelated()
      if unrelated then
        finish("failure", unrelated_message(unrelated))
        return
      end
      if not youtube then return end
      if not state.launched.discord then
        focus(youtube); layout("preselect d")
        if state.report then pcall(state.report, "running", "Launching Discord.") end
        launch("discord", o.launch("discord"))
        return
      end
      if not discord then return end
      if not state.launched.btop then
        focus(youtube); layout("splitratio 1 exact")
        focus(discord); layout("preselect d")
        if state.report then pcall(state.report, "running", "Launching btop.") end
        launch("btop", o.launch("omarchy launch tui btop"))
        return
      end
      if not btop then return end
      if find(is_discord_startup) then return end
      if btop.floating == true then
        -- Use the reconciled window itself, never the focused window or a class selector.
        local tiled, result = pcall(function()
          return hl.dispatch(hl.dsp.window.float({ action = "off", window = btop }))
        end)
        if not tiled or result == false then
          finish("failure", "Dashboard could not tile the captured btop window.")
          return
        end
      end
      local problem = tiled_problem()
      if problem then finish("failure", "Dashboard not arranged: " .. problem); return end
      if arrange_partial() then
        problem = tiled_problem()
        if problem then finish("failure", "Dashboard not arranged: " .. problem)
        else finish("success", "Dashboard arranged.") end
      else
        finish("failure", unrelated_message(blocked_by_unrelated()))
      end
    end, debug.traceback)
    state.busy = false
    if not ok then finish("failure", "Boot dashboard failed; LG workspace 1 may be partially arranged.") end
  end

  function state:start(report)
    local function report_with_windows(result, message)
      if not report then return end
      local ok, details = pcall(function()
        if not workspace then return "youtube=unknown discord=unknown btop=unknown" end
        local youtube, discord, btop = find(is_youtube), find(is_discord), find(is_btop)
        local function observed(window) return window and "observed" or "missing" end
        return "youtube=" .. observed(youtube) .. " discord=" .. observed(discord) .. " btop=" .. observed(btop)
      end)
      report(result, (message or "") .. " " .. (ok and details or "youtube=unknown discord=unknown btop=unknown"))
    end
    state.report = report_with_windows
    local function refuse(reason)
      state.done = true
      pcall(state.report, "refusal", reason)
      return false, reason
    end
    if active_run then return refuse("Another dashboard run is active.") end
    local ok, reason = xpcall(function()
      workspace = M.workspace(hl, o)
      if not workspace then return "HDMI-A-1 is unavailable." end
      for _, window in ipairs(hl.get_workspace_windows(workspace) or {}) do
        if window.mapped then
          return "LG workspace 1 contains a mapped window (class=" .. tostring(window.class or "unknown") ..
            ", workspace=" .. workspace .. ")."
        end
      end
      for _, window in ipairs(hl.get_windows()) do
        if dashboard_transient(window) then
          local location = window.workspace and (window.workspace.name or window.workspace.id) or "unknown"
          return "A dashboard app window already exists (class=" .. tostring(window.class or "unknown") ..
            ", workspace=" .. tostring(location) .. ")."
        end
      end
    end, debug.traceback)
    if not ok then return refuse("Unable to inspect dashboard prerequisites.") end
    if reason then return refuse(reason) end
    active_run = state
    local started = xpcall(function()
      state.report("running", "Launching YouTube.")
      state.deadline = hl.timer(function()
        if state.done then return end
        local timeout_ok = xpcall(function()
          reconcile()
          local unrelated = blocked_by_unrelated()
          if not unrelated then arrange_partial() end
          finish("timeout", "Dashboard timed out; launched windows were left in place.")
        end, debug.traceback)
        if not timeout_ok then finish("failure", "Dashboard failed during timeout cleanup.") end
      end, { timeout = DEADLINE_MS, type = "oneshot" })
      for _, event in ipairs({ "window.open", "window.class", "window.title", "window.close", "window.destroy" }) do
        table.insert(state.subscriptions, hl.on(event, function()
          local callback_ok = pcall(defer_advance)
          if not callback_ok then finish("failure", "Dashboard event handling failed.") end
        end))
      end
      launch("youtube", o.launch(o.launch_webapp("https://youtube.com")))
      defer_advance()
    end, debug.traceback)
    if not started then finish("failure", "Dashboard failed to start."); return false, "Dashboard failed to start." end
    return true
  end

  return state
end

-- Returns false without touching an existing status file on invalid/reused IDs
-- or I/O failure. The status file is a single line: STATE<TAB>message.
local function submit(id, startup)
  local ok, result, detail = pcall(function()
    local path = status_path(id)
    if not path then return false, "Invalid request ID or XDG_RUNTIME_DIR." end
    local existing = io.open(path, "r")
    if existing then existing:close(); return false, "Request ID already exists." end
    local function report(status, message)
      local temporary = path .. ".tmp"
      local file = assert(io.open(temporary, "w"))
      local wrote = file:write(status, "\t", (message or ""):gsub("[\r\n\t]", " "), "\n")
      local closed = file:close()
      assert(wrote and closed)
      assert(os.rename(temporary, path))
      if startup and status == "refusal" then
        pcall(function() hl.exec_cmd(o.notify(message)) end)
      end
    end
    report("pending", "Checking prerequisites.")
    return M.new({ hl = hl, o = o }):start(report)
  end)
  if not ok then return false, "Dashboard request I/O failed." end
  return result, detail
end

function M.run(id)
  return submit(id, false)
end

local startup_serial = 0
function M.install()
  hl.on("hyprland.start", function()
    pcall(function()
      if consume_boot(os.getenv("HOME") or "") then
        local id, path
        repeat
          startup_serial = startup_serial + 1
          id = "startup-" .. tostring(os.time()) .. "-" .. tostring(startup_serial)
          path = status_path(id)
          if not path then return end
          local existing = io.open(path, "r")
          if existing then existing:close() else break end
        until false
        submit(id, true)
      end
    end)
  end)
end

return M

-- Isolated mocks: never interact with a running compositor or boot marker.
local dashboard = assert(loadfile('hypr/.config/hypr/boot-dashboard.lua'))()
local tmp = assert(io.popen('mktemp -d /tmp/opencode/dashboard-tests-XXXXXXXX'))
local runtime = assert(tmp:read('*l'))
assert(tmp:close())
local getenv = os.getenv
local open = io.open
io.open = function(path, ...)
  assert(not path:find('boot%-dashboard%-boot%-id') and path ~= '/proc/sys/kernel/random/boot_id', 'manual run touched boot guard')
  return open(path, ...)
end
os.getenv = function(key) if key == 'XDG_RUNTIME_DIR' then return runtime end return getenv(key) end
local windows, global, log, timers, handlers, options
local function reset()
  windows, global, log, timers, handlers, options = {}, {}, {}, {}, {}, {}
  hl = {
    get_monitor = function(name) if options.missing then return nil end return {name=name, active_workspace={name=options.lg_workspace or '7'}} end,
    get_workspace_windows = function() return windows end,
    get_windows = function() return global end,
    get_active_window = function() return options.active end,
    get_active_monitor = function() return options.monitor or {name='DP-1',active_workspace={name='1'}} end,
    get_last_window = function() return options.last end,
    get_window = function(selector)
      for _,w in ipairs(global) do if 'address:'..w.address==selector then return w end end
    end,
    get_config = function() if options.fail then error('config') end return {top=4,bottom=4} end,
    exec_cmd = function(cmd) table.insert(log,cmd) end,
    dispatch = function(cmd)
      if type(cmd)=='table' and cmd.kind=='float' then
        table.insert(log, 'float:'..cmd.window.address..':'..cmd.action)
        if options.float_error then error('mocked tiling failure') end
        if options.float_false then return false end
        if not options.float_no_effect then cmd.window.floating=false end
        if options.remove_btop then
          for i,w in ipairs(windows) do if w==cmd.window then table.remove(windows,i); break end end
        end
      else
        table.insert(log,cmd)
        if options.remove_after_layout and cmd=='layout:splitratio 0.664 exact' then table.remove(windows,3) end
      end
    end,
    dsp = {focus=function(v) return 'focus:' .. (v.window or v.workspace or v.monitor) end,
      layout=function(v) return 'layout:' .. v end,
      window={float=function(v) return {kind='float', action=v.action, window=v.window} end}},
    timer = function(cb, opt)
      local t = {callback=cb, opts=opt, enabled=true}
      function t:set_enabled(v) self.enabled=v end
      table.insert(timers,t); return t
    end,
    on = function(event, cb)
      local h={event=event, callback=cb, enabled=true}
      function h:remove() self.enabled=false end
      table.insert(handlers,h); return h
    end,
  }
  o = {workspaces={workspace_id=function(_, slot) assert(slot==1); return 6 end}, launch=function(x) return 'launch:'..x end,
    launch_webapp=function(x) return 'web:'..x end, notify=function(x) return 'notify:'..x end}
end
local function flush()
  local i=1
  while i<=#timers do local t=timers[i]; i=i+1
    if t.enabled and t.opts.timeout==1 then t.enabled=false; t.callback() end
  end
end
local function emit()
  for _,h in ipairs(handlers) do if h.enabled then h.callback() end end
  flush()
end
local function status(id)
  local f=assert(io.open(runtime..'/hypr-dashboard-'..id..'.status')); local s=f:read('*l'); f:close(); return s
end
local function check(id, prefix) assert(status(id):match('^'..prefix..'\t'), status(id)) end
local function has(s) for _,x in ipairs(log) do if x==s then return true end end end
local function clean() for _,t in ipairs(timers) do assert(not t.enabled) end for _,h in ipairs(handlers) do assert(not h.enabled) end end
local function window(class,id,title) return {mapped=true,class=class,address=id,initial_title=title,size={y=496},floating=false} end
local function add(w) table.insert(windows,w); emit() end
local function timeout() for _,t in ipairs(timers) do if t.enabled and t.opts.timeout==60000 then t.callback() end end end

reset(); options.missing=true; assert(not dashboard.run('missing')); check('missing','refusal'); assert(#log==0)
reset(); windows[1]=window('other','x'); assert(not dashboard.run('occupied')); check('occupied','refusal'); assert(#log==0)
assert(status('occupied'):find('class=other, workspace=6', 1, true))
reset(); global[1]=window('discord','x','Updater'); global[1].workspace={name='9'}
assert(not dashboard.run('elsewhere')); check('elsewhere','refusal'); assert(#log==0)
assert(status('elsewhere'):find('class=discord, workspace=9', 1, true))
reset(); assert(dashboard.run('first')); check('first','running'); assert(not dashboard.run('overlap')); check('overlap','refusal'); check('first','running')
assert(not dashboard.run('first')); check('first','running')
flush(); add(window('brave-youtube.com__-Default','y')); assert(has('launch:discord'))
assert(status('first'):find('youtube=observed discord=missing btop=missing', 1, true))
add(window('discord','d','Discord')); assert(has('launch:omarchy launch tui btop'))
add(window('org.omarchy.btop','b')); check('first','success'); clean()
assert(status('first'):find('youtube=observed discord=observed btop=observed', 1, true))
assert(has('layout:splitratio 0.664 exact')); assert(has('focus:HDMI-A-1')); assert(has('focus:7'))
-- Fresh state, and manual runs do not read or write the boot marker.
windows={}; global={}; assert(dashboard.run('again')); add(window('brave-youtube.com__-Default','y'))
timeout(); check('again','timeout'); clean()
assert(status('again'):find('youtube=observed discord=missing btop=missing', 1, true))
reset(); assert(dashboard.run('failure')); flush(); add(window('brave-youtube.com__-Default','y')); add(window('discord','d','Discord')); options.fail=true; add(window('org.omarchy.btop','b')); check('failure','failure'); clean()
reset(); assert(dashboard.run('late')); flush(); add(window('other','x')); check('late','failure'); clean()
reset(); assert(not dashboard.run('../bad')); assert(#log==0)
-- A failing status update cannot escape a compositor callback or prevent cleanup.
reset(); assert(dashboard.run('broken-status')); flush()
local rename = os.rename
os.rename = function() error('mocked runtime I/O failure') end
timeout(); os.rename = rename; clean()
-- Bad runtime I/O must not escape the invocation or launch anything.
reset()
os.getenv=function(key) if key=='XDG_RUNTIME_DIR' then return '/nonexistent/dashboard' end return getenv(key) end
assert(not dashboard.run('io')); assert(#log==0)
os.getenv=getenv
io.open=open
-- Simulate the startup marker entirely in memory, including a second start.
reset()
local marker, executes = nil, 0
local execute, time = os.execute, os.time
os.execute = function() executes=executes+1; return true end
os.time = function() return 12345 end
os.getenv = function(key) if key=='HOME' then return '/mock-home' elseif key=='XDG_RUNTIME_DIR' then return runtime end return getenv(key) end
io.open = function(path, mode)
  if path == '/proc/sys/kernel/random/boot_id' then return {read=function() return 'boot-id' end, close=function() return true end} end
  if path == '/mock-home/.local/state/hypr/boot-dashboard-boot-id' then
    if mode=='r' then if not marker then return nil end return {read=function() return marker end, close=function() return true end} end
    return {write=function(_, value) marker=value end, close=function() return true end}
  end
  return open(path, mode)
end
dashboard.install(); local start=handlers[1].callback
start(); assert(marker=='boot-id'); assert(executes==1)
check('startup-12345-1','running')
add(window('brave-youtube.com__-Default','y'))
assert(status('startup-12345-1'):find('youtube=observed discord=missing btop=missing', 1, true))
timeout(); check('startup-12345-1','timeout')
assert(status('startup-12345-1'):find('youtube=observed discord=missing btop=missing', 1, true))
local count=#log; start(); assert(#log==count and executes==1)
io.open=open; os.execute=execute; os.time=time; os.getenv=getenv
print('dashboard isolated checks: ok')

-- Tiling targets only the btop captured by this run, and success requires all
-- three captured windows to remain present and tiled after layout.
os.getenv = function(key) if key == 'XDG_RUNTIME_DIR' then return runtime end return getenv(key) end
local function dashboard_windows(id, settings)
  reset(); for k,v in pairs(settings or {}) do options[k]=v end
  assert(dashboard.run(id)); flush()
  local youtube=window('brave-youtube.com__-Default','y'); youtube.floating=options.youtube_floating or false; add(youtube)
  local discord=window('discord','d','Discord'); discord.floating=options.discord_floating or false; add(discord)
  local other=window('org.omarchy.btop','other'); other.floating=true; global[1]=other
  local unrelated=window('other','unrelated'); unrelated.floating=true; global[2]=unrelated
  local btop=window('org.omarchy.btop','b'); btop.floating=not options.already_tiled; add(btop)
  assert(has('launch:omarchy launch tui btop'))
  assert(not has('float:other:off') and not has('float:unrelated:off'))
  assert(other.floating and unrelated.floating)
  return btop
end
local btop=dashboard_windows('floating-btop')
check('floating-btop','success'); assert(has('float:b:off') and not btop.floating)
assert(has('layout:splitratio 0.664 exact')); clean()
dashboard_windows('tiled-btop', {already_tiled=true})
check('tiled-btop','success'); assert(not has('float:b:off')); clean()
for _, case in ipairs({
  {'tiling-error', {float_error=true}, 'could not tile'},
  {'tiling-false', {float_false=true}, 'could not tile'},
  {'tiling-no-effect', {float_no_effect=true}, 'btop window is floating'},
  {'btop-absent', {remove_btop=true}, 'btop window is absent'},
  {'youtube-floating', {youtube_floating=true}, 'YouTube window is floating'},
  {'discord-floating', {discord_floating=true}, 'Discord window is floating'},
  {'absent-after-layout', {remove_after_layout=true}, 'btop window is absent'},
}) do
  dashboard_windows(case[1], case[2]); check(case[1],'failure')
  assert(status(case[1]):find(case[3], 1, true), status(case[1])); clean()
end
os.getenv=getenv
print('dashboard tiling checks: ok')

-- Lifecycle safeguards adapted to empty-target preflight: windows appear only
-- after the run starts, and dashboard windows explicitly report tiled state.
os.getenv = function(key) if key == 'XDG_RUNTIME_DIR' then return runtime end return getenv(key) end
local function count(value)
  local n=0; for _,entry in ipairs(log) do if entry==value then n=n+1 end end; return n
end
local function user_window()
  local user=window('user','user')
  user.monitor={name='DP-1',active_workspace={name='1'}}; user.workspace={name='1'}
  return user
end

-- Dashboard focus may put LG on the target workspace. An updater must not
-- replace the genuine user context or overwrite the previously displayed LG workspace.
reset(); local user=user_window(); global[1]=user; options.active=user; options.lg_workspace='7'
assert(dashboard.run('restore-updater')); flush()
add(window('brave-youtube.com__-Default','y')); assert(has('launch:discord'))
options.lg_workspace='6'; options.active=window('discord','u','Discord Updater')
add(options.active); assert(not has('launch:omarchy launch tui btop'))
table.remove(windows,2); add(window('discord','d','Discord'))
assert(has('launch:omarchy launch tui btop'))
add(window('org.omarchy.btop','b')); check('restore-updater','success'); clean()
assert(has('focus:address:user') and not has('focus:address:u'))
assert(has('focus:HDMI-A-1') and has('focus:7'))
assert(has('layout:splitratio 0.664 exact') and has('layout:preselect none'))
assert(has('layout:splitratio 1.0059880239521 exact') or has('layout:splitratio 1.0059880239520957 exact'))
for _,entry in ipairs(log) do
  local direction=entry:match('^layout:preselect%s+(%S+)$')
  if direction and direction~='d' then assert(not direction:sub(1,1):match('[lrutdb]')) end
end

-- If the first active window is dashboard-owned, the last genuine user
-- window is the fallback rather than the updater itself.
reset(); user=user_window(); global[1]=user; options.last=user
options.active=window('discord','u','Discord Updater'); options.lg_workspace='8'
assert(dashboard.run('updater-fallback')); flush()
add(window('brave-youtube.com__-Default','y')); timeout()
check('updater-fallback','timeout'); clean()
assert(has('focus:address:user') and not has('focus:address:u'))
assert(has('focus:HDMI-A-1') and has('focus:8'))

-- A real empty workspace is still a restorable user context.
reset(); assert(dashboard.run('empty-focus')); flush()
add(window('brave-youtube.com__-Default','y')); timeout()
check('empty-focus','timeout'); clean()
assert(has('focus:DP-1') and has('focus:1'))
assert(has('focus:HDMI-A-1') and has('focus:7'))

-- A Discord splash is not main-window readiness and does not abort launch.
reset(); assert(dashboard.run('discord-splash')); flush()
add(window('brave-youtube.com__-Default','y'))
add(window('discord','s','Discord Starting'))
check('discord-splash','running'); assert(not has('launch:omarchy launch tui btop'))
table.remove(windows,2); add(window('discord','d','Discord'))
assert(has('launch:omarchy launch tui btop'))
add(window('org.omarchy.btop','b')); check('discord-splash','success'); clean()

-- Discord's main window can start with a Friends or channel title.
for index,title in ipairs({'Discord', 'Friends - Discord', '#general - My Server - Discord'}) do
  local id='discord-main-title-'..index
  reset(); assert(dashboard.run(id)); flush()
  add(window('brave-youtube.com__-Default','y'))
  add(window('discord','d',title))
  assert(has('launch:omarchy launch tui btop'), 'btop not launched for '..title)
  assert(count('launch:omarchy launch tui btop')==1)
  add(window('org.omarchy.btop','b')); check(id,'success'); clean()
end

-- Merely containing Discord does not make an updater/splash a ready main window.
for index,title in ipairs({'Discord Updater', 'Discord Starting', 'Discord Canary', 'Friends - Discord Updater', ''}) do
  local id='discord-startup-title-'..index
  reset(); assert(dashboard.run(id)); flush()
  add(window('brave-youtube.com__-Default','y'))
  add(window('discord','s',title))
  check(id,'running'); assert(not has('launch:omarchy launch tui btop'))
  timeout(); check(id,'timeout'); clean()
  assert(not has('launch:omarchy launch tui btop'))
end

-- An observed target that closes is not substituted by another window of the
-- same class or relaunched. The replacement is an unrelated late occupant.
reset(); assert(dashboard.run('closed-target')); flush()
add(window('brave-youtube.com__-Default','y')); assert(count('launch:discord')==1)
table.remove(windows,1); emit(); check('closed-target','running')
add(window('brave-youtube.com__-Default','replacement'))
check('closed-target','failure'); clean()
assert(count('launch:discord')==1 and count('launch:web:https://youtube.com')==1)
assert(not has('focus:address:replacement'))

reset(); assert(dashboard.run('closed-timeout')); flush()
add(window('brave-youtube.com__-Default','y'))
table.remove(windows,1); emit(); timeout()
check('closed-timeout','timeout'); clean()
assert(count('launch:discord')==1 and count('launch:web:https://youtube.com')==1)
assert(has('layout:preselect none'))

-- Deadline inspection must notice a late unrelated occupant even without an
-- event and must not mutate layout through it.
reset(); assert(dashboard.run('deadline-occupant')); flush()
table.insert(windows,window('brave-youtube.com__-Default','y'))
table.insert(windows,window('unrelated','x','Late Window'))
timeout(); check('deadline-occupant','timeout'); clean()
assert(not has('layout:preselect d') and not has('layout:splitratio 1 exact'))
assert(status('deadline-occupant'):find('youtube=observed discord=missing btop=missing',1,true))

-- A persistent Discord transient prevents deadline arrangement even if all
-- three main windows have appeared without their final event.
reset(); assert(dashboard.run('deadline-transient')); flush()
add(window('brave-youtube.com__-Default','y'))
add(window('discord','d','Discord'))
table.insert(windows,window('discord','s','Discord Starting'))
table.insert(windows,window('org.omarchy.btop','b'))
timeout(); check('deadline-transient','timeout'); clean()
assert(not has('layout:splitratio 0.664 exact'))
assert(status('deadline-transient'):find('youtube=observed discord=observed btop=observed',1,true))

-- A deadline layout exception still clears callbacks and restores user focus.
reset(); user=user_window(); global[1]=user; options.active=user
assert(dashboard.run('deadline-error')); flush()
add(window('brave-youtube.com__-Default','y')); add(window('discord','d','Discord'))
table.insert(windows,window('org.omarchy.btop','b')); options.fail=true
timeout(); check('deadline-error','failure'); clean()
assert(status('deadline-error'):find('failed during timeout cleanup',1,true))
assert(has('layout:preselect none') and has('focus:address:user'))
assert(has('focus:HDMI-A-1') and has('focus:7'))
os.getenv=getenv
print('dashboard lifecycle checks: ok')

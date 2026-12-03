-- Learn how to configure Hyprland: https://wiki.hypr.land/Configuring/Start/

-- Omarchy's bootstrap keeps path setup out of this user config.
dofile((os.getenv("OMARCHY_PATH") or "/usr/share/omarchy") .. "/default/hypr/bootstrap.lua")

-- Disable all Omarchy default bindings. Add your own in hypr/bindings.lua.
-- omarchy_default_bindings = false
--
-- Or disable only bindings for Omarchy's preinstalled apps/web apps while
-- keeping core window-manager bindings:
-- omarchy_preinstalled_bindings = false
--
-- Disable Omarchy's default touchpad gestures. Add your own in hypr/input.lua.
-- omarchy_default_gestures = false

-- Load Omarchy defaults.
require("default.hypr.omarchy")

-- Put your personal overrides in these files. They're loaded after Omarchy's
-- defaults so package updates can improve the defaults without rewriting your
-- ~/.config/hypr files.
require("hypr.monitors")
require("hypr.input")
require("hypr.bindings")
require("hypr.looknfeel")
require("hypr.autostart")

-- Toggle config flags dynamically.
require("default.hypr.toggles")

-- Add any other personal Hyprland configuration below.
-- o.window("qemu", { workspace = "5" })
local dashboard = require("hypr.boot-dashboard")
local function place_dashboard()
  local workspace, monitor = dashboard.workspace(hl, o)
  for index, class in ipairs({ "^brave-youtube\\.com__-Default$", "^discord$", "^org\\.omarchy\\.btop$" }) do
    o.window(class, {
      name = "boot-dashboard-" .. index,
      enabled = workspace ~= nil,
      monitor = monitor and (monitor.name .. " silent") or nil,
      workspace = workspace and (workspace .. " silent") or "unset",
    })
  end
end
place_dashboard()
hl.on("hyprland.start", place_dashboard)
hl.on("monitor.added", place_dashboard)
o.window("^(steam_app_[0-9]+|cs2)$", { monitor = "DP-2" })

-- Open Bitwarden on the Dell's current workspace, regardless of connector.
o.window("^Bitwarden$", { monitor = "desc:Dell Inc. Dell S2417DG #ASM4NFO2WRbd" })

-- Battle.net's settings popups reuse the main launcher's class and title.
-- Preserve their requested size and position instead of forcing centered 1280x800 windows.
o.window({ class = "^steam_app_battlenet$", title = "^Battle\\.net$" }, {
  center = false,
  size = { "window_w", "window_h" },
  no_follow_mouse = true,
})

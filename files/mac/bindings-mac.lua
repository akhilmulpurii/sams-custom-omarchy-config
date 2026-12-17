-- Mac-style Cmd shortcuts, on keys Omarchy leaves free. Omarchy itself already
-- provides SUPER + A/C/V/X. Each sends the matching Ctrl chord to the focused app.
local function send_once(mods, key)
  hl.dispatch(hl.dsp.send_key_state({ mods = mods, key = key, state = "down" }))
  hl.timer(function()
    hl.dispatch(hl.dsp.send_key_state({ mods = mods, key = key, state = "up" }))
  end, { timeout = 50, type = "oneshot" })
end

local function in_terminal()
  local window = hl.get_active_window()
  for _, tag in ipairs(window and window.tags or {}) do
    if tag:gsub("%*$", "") == "terminal" then
      return true
    end
  end
  return false
end

-- Terminals are skipped unless given their own chord: there Ctrl+Z suspends the
-- running program, and Ctrl+R/P/B are shell keys.
local function mac_key(mods, key, terminal_mods)
  return function()
    if not in_terminal() then
      send_once(mods, key)
    elseif terminal_mods then
      send_once(terminal_mods, key)
    end
  end
end

o.bind("SUPER + Z", "Undo", mac_key("CTRL", "Z"))
o.bind("SUPER + SHIFT + Z", "Redo", mac_key("CTRL SHIFT", "Z"))
o.bind("SUPER + R", "Reload", mac_key("CTRL", "R"))
o.bind("SUPER + N", "New window", mac_key("CTRL", "N", "CTRL SHIFT"))
o.bind("SUPER + P", "Print", mac_key("CTRL", "P"))
o.bind("SUPER + B", "Bold", mac_key("CTRL", "B"))

-- In browsers these keys act as they do on a Mac. Everywhere else they keep
-- Omarchy's default action, given here as the fallback.
local function in_browser()
  local window = hl.get_active_window()
  for _, tag in ipairs(window and window.tags or {}) do
    if tag:gsub("%*$", "") == "chromium-based-browser" or tag:gsub("%*$", "") == "firefox-based-browser" then
      return true
    end
  end
  return false
end

local function browser_key(mods, key, fallback)
  return function()
    if in_browser() then
      send_once(mods, key)
    else
      fallback()
    end
  end
end

o.rebind("SUPER + W", "Close window (browser: close tab)", browser_key("CTRL", "W", function()
  hl.dispatch(hl.dsp.window.close())
end))
o.rebind("SUPER + T", "Toggle window floating/tiling (browser: new tab)", browser_key("CTRL", "T", function()
  hl.dispatch(hl.dsp.window.float({ action = "toggle" }))
end))
o.rebind("SUPER + F", "Full screen (browser: find)", browser_key("CTRL", "F", function()
  hl.dispatch(hl.dsp.window.fullscreen({ mode = "fullscreen" }))
end))
o.rebind("SUPER + L", "Cycle workspace layout (browser: address bar)", browser_key("CTRL", "L", function()
  hl.exec_cmd("omarchy-hyprland-workspace-layout-toggle")
end))
o.rebind("SUPER + SHIFT + T", "Activity (browser: reopen closed tab)", browser_key("CTRL SHIFT", "T", function()
  hl.exec_cmd("omarchy-launch-tui btop")
end))

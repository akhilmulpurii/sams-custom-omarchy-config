-- Three-finger swipes. Down pulls the AI console in from the top and up pushes
-- it away. This replaces Omarchy's menu gesture on swipe down.
local function console(show)
  return function()
    local ws = hl.get_workspace("special:qconsole")
    local visible = ws ~= nil and ws.visible == true
    if visible ~= show then
      hl.dispatch(hl.dsp.workspace.toggle_special("qconsole"))
    end
  end
end

hl.gesture({ fingers = 3, direction = "up", action = "unset" })
hl.gesture({ fingers = 3, direction = "down", action = "unset" })
hl.gesture({ fingers = 3, direction = "up", action = console(false) })
hl.gesture({ fingers = 3, direction = "down", action = console(true) })

-- Workspace swipes, inverted: swiping left goes to the next
-- workspace. Four fingers take the active window along, in the same direction.
for direction, workspace in pairs({ left = "r+1", right = "r-1" }) do
  hl.gesture({ fingers = 3, direction = direction, action = "unset" })
  hl.gesture({ fingers = 3, direction = direction, action = function() hl.dispatch(hl.dsp.focus({ workspace = workspace })) end })
  hl.gesture({ fingers = 4, direction = direction, action = "unset" })
  hl.gesture({ fingers = 4, direction = direction, action = function() hl.dispatch(hl.dsp.window.move({ workspace = workspace })) end })
end

-- Four-finger up opens the Omarchy menu and down closes it. Down replaces
-- Omarchy's fullscreen gesture. Exposé's own four-finger swipes are off in its
-- settings.
hl.gesture({ fingers = 4, direction = "down", action = "unset" })
hl.gesture({ fingers = 4, direction = "up", action = function() hl.exec_cmd("omarchy-menu summon root") end })
hl.gesture({ fingers = 4, direction = "down", action = function() hl.exec_cmd("omarchy-menu close") end })

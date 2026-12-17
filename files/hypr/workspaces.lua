-- Workspace assignments. Rules apply as a window opens; later rules win.
--
--   1  terminals      2  browser      3  other tiled GUI apps
--   4  WhatsApp       5  YouTube, YouTube Music, X
--
-- These apply on tiled and scrolling workspaces only. Floating windows, and
-- anything opened while on a floating workspace (Super + L), open wherever you
-- are. You can still move any window by hand.

-- Web app classes look like "brave-x.com__-Default".
local function webapp(hosts)
  return "^[^.]+-(www\\.)?(" .. hosts .. ")__.*$"
end

-- Everything lands on 3 unless a rule below says otherwise.
o.window(".*", { workspace = "3" })

o.window({ tag = "terminal" }, { workspace = "1" })
o.window(o.chromium_browsers, { workspace = "2" })
o.window({ tag = "firefox-based-browser" }, { workspace = "2" })
o.window(webapp("web\\.whatsapp\\.com"), { workspace = "4" })
o.window(webapp("(music\\.)?youtube\\.com|x\\.com"), { workspace = "5" })

-- Floating windows stay put: dialogs, plus every app, title and tag that
-- Omarchy (or a rule loaded before this file) floats. "float = true" alone
-- misses those, since float rules haven't taken effect yet at this point.
o.window({ float = true }, { workspace = "unset" })
o.window({ modal = true }, { workspace = "unset" })
local floating = o.floating_apps or {}
for _, class in ipairs(floating.class or {}) do
  o.window({ class = class }, { workspace = "unset" })
end
for _, title in ipairs(floating.title or {}) do
  o.window({ title = title }, { workspace = "unset" })
end
for tag in pairs(floating.tags or {}) do
  o.window({ tag = tag }, { workspace = "unset" })
end

-- Omarchy tags every window that opens on a floating workspace.
o.window({ tag = "omarchy-mode-opened" }, { workspace = "unset" })

-- Keep Omarchy's hiding of the browser's "is sharing" popup.
o.window({ title = ".*is sharing.*" }, { workspace = "special silent" })

# Omarchy setup: replication guide

This repo rebuilds Sam's Omarchy customizations on another machine, and you pick which parts.
It's written for **Claude Code on that machine**: clone the repo, `cd` into it, start
`claude`, and say:

> Follow README.md in this folder to set up my Omarchy machine.

Claude checks the hardware, shows a menu of everything below, and asks how you want each part
you pick: Sam's version, a customized one, or none at all. It works on x86_64 and aarch64,
including Apple Silicon running Asahi.

| Part | Sam's version |
|---|---|
| Mac-style keybindings (MacBooks only) | Cmd shortcuts for undo, reload and so on; Cmd+W/T/F/L act like a Mac in browsers |
| Touchpad scrolling | Natural scroll |
| Trackpad gestures | 3 fingers: AI console and workspaces; 4 fingers: Omarchy menu and move window |
| Workspace rules | 1 terminals, 2 browser, 3 other apps, 4 WhatsApp, 5 YouTube/X; off on floating workspaces |
| Theme | A palette drawn from your wallpapers, upscaled to 5K, each with a 10 s one-shot animated intro |
| App icons | Stock (Original) |
| Apps | Feishin, Jellium Desktop |
| VPN | NetBird client |

Everything in `files/` is a working copy from the original machine. Paths below are relative
to this folder.

---

## Instructions for Claude

You're setting up a fresh Omarchy machine using Sam's setup as the template. **Every part is
optional, and the user chooses.** Use the `omarchy` skill for config work and
`omarchy-make-theme` for the theme. Rules:

- **Back up before editing**: copy any file you change to `<file>.bak.<timestamp>`.
- **Detect the machine first** (section 0). That decides whether to offer the Mac keybindings
  and which packages to install. The guide works on both aarch64 and x86_64.
- After every Hyprland change, run `hyprctl reload` and check `hyprctl configerrors`.

### How to run this: ask, then build

1. Run section 0 (detection). It only reads the system and changes nothing.
2. **Show the menu.** Use AskUserQuestion with `multiSelect: true`. It takes at most 4 options
   per question, so split the menu over two questions. Pre-describe each one in plain words:
   - Question A, "Input & windows": Mac-style keybindings (only list on a MacBook), touchpad
     natural scroll, trackpad gestures, workspace rules
   - Question B, "Look & apps": custom theme from wallpapers (with optional animation),
     stock app icons, Jellyfin apps (Feishin, Jellium Desktop), NetBird VPN client
3. **For each part they picked, in order, ask that section's "Ask" questions**, then build
   it. Sam's setup is always the first option, marked "(Recommended)". Every section also
   accepts "customize", where you ask follow-ups in chat and adapt the files from `files/`.
   Don't ask about parts they didn't pick.
4. Before any `sudo` step, package install or long render, say what it will do and how long
   it takes.
5. Finish with the summary in "When you're done".

The files in `files/` are Sam's exact config. When the user customizes something, edit a copy
of the file to match. Never apply Sam's version and then patch it afterwards.

### 0. Detect the machine

```bash
uname -m                                                    # aarch64 or x86_64
cat /sys/class/dmi/id/sys_vendor 2>/dev/null                # "Apple Inc." on Intel Macs and some Asahi kernels
tr -d '\0' < /proc/device-tree/compatible 2>/dev/null; echo # contains "apple," on Apple Silicon (Asahi)
vulkaninfo --summary 2>/dev/null | grep -iE 'driverName|conformanceVersion'
```

It's a **MacBook** if `sys_vendor` is `Apple Inc.` or the device tree contains `apple,`.
Remember the architecture for section 6, and the Vulkan result for section 6b.

### 0b. Mac-style keybindings (only on a MacBook)

Only offer this part in the menu if section 0 found a MacBook. On a Mac keyboard, Super is the
Cmd key. If it isn't picked, leave `~/.config/hypr/bindings.lua` alone.

**Ask:** which shortcuts to add?
- **All of them (Recommended)**: everything in the table below
- **Basic only**: undo, redo, reload, new window, print and bold. No browser changes.
- **Browser only**: the Super+W/T/F/L and Super+Shift+T browser behaviour
- **Customize**: ask which keys they want, and which Ctrl chord each one should send

Append the matching parts of `files/mac/bindings-mac.lua` to `~/.config/hypr/bindings.lua`.
Always keep the helper functions (`send_once`, `in_terminal`, `mac_key`, `in_browser`,
`browser_key`) that the chosen bindings use. All of them:

| Shortcut | Action |
|---|---|
| Super+Z / Super+Shift+Z | Undo / Redo (sends Ctrl+Z / Ctrl+Shift+Z) |
| Super+R | Reload (Ctrl+R) |
| Super+N | New window (Ctrl+N, or Ctrl+Shift+N in terminals) |
| Super+P / Super+B | Print / Bold (Ctrl+P / Ctrl+B) |
| Super+W | Close the tab in browsers; close the window elsewhere (Omarchy default) |
| Super+T | New tab in browsers; toggle floating elsewhere |
| Super+F | Find in browsers; full screen elsewhere |
| Super+L | Address bar in browsers; cycle the workspace layout elsewhere |
| Super+Shift+T | Reopen the closed tab in browsers; btop elsewhere |

Omarchy already gives Super+A/C/V/X (select all, copy, paste, cut). In terminals, Super+Z, R, P
and B do nothing, because Ctrl+Z suspends and Ctrl+R/P/B are shell keys. Browser detection uses
the `chromium-based-browser` and `firefox-based-browser` window tags. Ask the user to try
Super+W and Super+T in their browser, because these can't be tested without them.

### 1. Touchpad natural scroll

Only offer it if `hyprctl devices` lists a touchpad. Picking it in the menu is the answer, so
there's nothing more to ask. Append `files/hypr/input-scroll.lua` to `~/.config/hypr/input.lua`.
This only affects the touchpad, so a mouse wheel is unchanged. If they want, also offer the
commented-out touchpad options at the top of Omarchy's `input.lua`: two-finger right-click
(`clickfinger_behavior`), `scroll_factor` and `disable_while_typing`.

### 2. Trackpad gestures

Only offer it if there's a touchpad.

**Ask** (one AskUserQuestion call, up to three questions):
- **3-finger up/down:** hide/show the drop-down AI console *(Recommended, Sam's)* · keep
  Omarchy's default · something else (ask what)
- **3-finger left/right:** switch workspace, inverted like macOS so left goes to the next one
  *(Recommended, Sam's)* · switch workspace, Omarchy's direction · something else
- **4-finger swipes:** up/down opens/closes the Omarchy menu and left/right moves the window to
  the next/previous workspace *(Recommended, Sam's)* · keep Omarchy's defaults · something else

Build the gesture block from `files/hypr/input-gestures.lua`, keeping only the groups they
chose Sam's version for, and write any custom ones in the same style. Append it to
`~/.config/hypr/input.lua` after the scroll block. Sam's full layout:

| Fingers | Up | Down | Left | Right |
|---|---|---|---|---|
| 3 | Hide the drop-down AI console | Show the AI console | Next workspace | Previous workspace |
| 4 | Open the Omarchy menu | Close the Omarchy menu | Move window to next workspace | Move window to previous workspace |

- The console gestures are idempotent: down when it's already open (or up when it's already
  hidden) does nothing. The console is the `special:qconsole` workspace. Make sure that name
  still matches what Omarchy uses (`grep -r qconsole /usr/share/omarchy/default/hypr`).
- Each gesture is unset before it's redefined, because Hyprland rejects two gestures on the
  same fingers and direction.
- If the **Exposé** shell plugin (`expose.window-overview`) is installed, turn off its
  four-finger swipes so they don't clash:
  `omarchy-shell expose gesture 4-up off` and `omarchy-shell expose gesture 4-down off`.
- Check that `omarchy-menu summon root` and `omarchy-menu close` exist on this Omarchy version.

### 3. Workspace rules

**Ask:**
- **Layout:** Sam's layout, shown in the table below *(Recommended)* · customize. For
  customize, ask in chat which apps or kinds of app (terminals, browser, tiled GUI apps,
  specific web apps or apps) go on which workspace. Find app classes with `hyprctl clients`.
  Web app classes look like `brave-<host>__-Default`, as in the `webapp()` helper.
- **Switch view:** follow the app to its workspace *(Recommended, Sam's)* · open it in the
  background (append `silent` to the workspace, for example `"4 silent"`)
- **Catch-all:** send every other tiled app to one workspace, which is 3 in Sam's layout
  *(Recommended)* · leave unlisted apps wherever they open (drop the `o.window(".*", …)` line)
- **Floating workspaces:** apply the rules only on tiled and scrolling workspaces, so apps opened
  while on a floating workspace (Super+L) stay there *(Recommended, Sam's)* · apply them in every
  layout (drop the `omarchy-mode-opened` rule)

Write `~/.config/hypr/workspaces.lua` from `files/hypr/workspaces.lua` with their answers. Keep
the float/modal `unset` block and the "is sharing" rule as they are. Then add this as the
**last line** of `~/.config/hypr/hyprland.lua`, so it sees every float rule loaded before it:

```lua
-- Which workspace each kind of app opens on. Keep this last, so it sees every
-- float rule above it.
require("hypr.workspaces")
```

Sam's layout:

| Workspace | What opens there |
|---|---|
| 1 | Terminals (any window tagged `terminal`) |
| 2 | Regular browser windows (Chromium-based and Firefox-based) |
| 3 | Every other app that tiles, including other web apps |
| 4 | WhatsApp web app |
| 5 | YouTube, YouTube Music and X web apps |

- Floating windows, modals, and everything Omarchy floats (`o.floating_apps`) are set to
  `workspace = "unset"`, so they open wherever the user is.
- The browser's "is sharing" popup keeps going to a silent special workspace, the same as
  Omarchy's default.
- Web app classes look like `brave-web.whatsapp.com__-Default`. If WhatsApp, YouTube,
  YouTube Music or X aren't installed as web apps yet, offer to add them with Omarchy's web
  app installer.
- Test before going live if you can, for example in a nested Hyprland session with stand-in
  windows that have the same classes. Check that floating windows aren't pulled to a
  workspace.

### 4. Custom theme from the user's wallpapers, with animated intros

**Ask in chat first:**
1. The path of the folder that holds their wallpapers, for example `~/Pictures/<something>`.
   Check that it exists, and count the images in it.
2. What to call the theme. Look at the pictures first, then suggest a name based on them.

**Then ask** (one AskUserQuestion call):
- **Colors:** dark theme drawn from the art *(Recommended, Sam's)* · light theme drawn from
  the art · tell Claude the mood or colors you want
- **Upscale:** to 5120x2880 (5K) with light sharpening *(Recommended)* · keep the original
  size (still cropped to 16:9 if needed) · don't touch the images
- **Animation:** every wallpaper gets a one-shot intro *(Recommended, Sam's)* · only some of
  them (ask which) · none, stills only
- **Intro style** (skip if no animation): 10 s that plays once and settles on the still
  *(Recommended, Sam's)* · a shorter 5–6 s intro · an intro plus a continuous loop (warn
  that a loop uses battery all the time)

Then build it the same way Sam's "Dune Ghibli" theme was built, adjusted to their answers. Its
palette and animation script are in `files/theme-reference/` as worked examples. **Don't
reuse the scene functions or the palette as they are**: the pictures will be different. With
animation on, rendering takes several minutes per clip, so say how long the whole batch will
take before starting.

**a. Look at every image** before choosing anything. Then write `colors.toml` in
`~/.config/omarchy/themes/<slug>/`, drawn from the set as a whole, and check that text stays
readable over every wallpaper. The reference palette is a dark theme: ink-navy background,
sand-coloured text and a spice-gold accent, with muted versions of the colours in the art.

**b. Upscale and crop to 16:9** at 5120x2880 with light sharpening. Leave the originals untouched:

```bash
magick SRC -filter Lanczos -resize 5120x2880^ -gravity center -extent 5120x2880 \
  -unsharp 0x1.2+0.5+0.01 -sampling-factor 4:4:4 -quality 92 OUT.jpg
```

**c. Name them with two-digit prefixes**, such as `01-<short-scene-name>.jpg`. Omarchy sorts
backgrounds as plain text, so without the leading zero, 10 would come before 2. Put them in
`backgrounds/`.

**d. Animate the chosen wallpapers.** Sam's default is a **10-second one-shot intro, with no
loop**, in `backgrounds/intros/<same-stem>.mp4`. Omarchy plays it at login, when the theme is
applied and when the wallpaper changes, then leaves the still on screen. For a shorter intro,
change `T` in `intro.py`. Only make `backgrounds/loops/<stem>.mp4` clips if the user asked for
a loop. A loop must be seamless (identical first and last frames), and the intro has to end on
the loop's first frame. Look at a stock animated theme in `/usr/share/omarchy/themes/*/backgrounds/`
for the format.

Use `files/theme-reference/intro.py` as the engine. It renders 3840x2160 at 24 fps with H.264,
CRF 21 and BT.709. Every clip shares the same structure:
- It fades up from dusk into daylight over the first ~2.4 seconds.
- A slow camera push-in eases out to zoom 1.0.
- Motion specific to the scene comes from masks (`poly`, `blob`, HSV masks) and displacement
  fields: clouds drift, grass and hair sway, cloth flutters, dust and sand streams, light beams
  breathe, eyes and jewels glint, torches flicker.
- All motion eases to zero, so **the last frame is identical to the still**. Test mode checks
  this ("end diff" should be 0 or close to it).

To adapt it, delete the Dune scene functions, write one new function per wallpaper with
coordinates in 1920x1080 units, and rebuild the `S = {stem: function}` table at the bottom.

```bash
python -m venv /tmp/anim && /tmp/anim/bin/pip install numpy opencv-python-headless
# ffmpeg must be installed
/tmp/anim/bin/python intro.py <bg-dir> <stem> test   <out-dir>   # 4-frame contact sheet + end-diff check
/tmp/anim/bin/python intro.py <bg-dir> <stem> render <out-dir>   # full 4K mp4 (several minutes each)
```

Look at the test sheets before rendering anything. Keep motion **subtle**: dust motes should
be fine, not the size of snowflakes, and auras and sand shouldn't look busy. Render about three
clips in parallel. Keep the script in `~/.local/share/<slug>-animation/intro.py` so the user can
add wallpapers later.

**e. Apply it** with `omarchy theme set "<Theme Name>"`. The active theme is a generated copy,
so re-run this after any later change to the theme folder. Check it with `owe status` and
`omarchy theme bg next`.

Notes:
- Omarchy's theme checker may say the large JPEGs "can't be read as an image". It gives up
  after 30 seconds. The files are fine.
- `omarchy theme bg intro disable` turns the intros off for every theme.

### 5. App icons

**Ask:** Original, each app's own stock icon *(Recommended, Sam's)* · Papercraft, Omarchy's
default, which redraws icons in the theme's colors · Arcade. List the sets that are really
available with `omarchy icons list`.

```bash
omarchy icons set Original    # or whichever they chose
```

Restart the shell with `omarchy restart shell` if the dock or launcher still shows the old
icons.

### 6. Apps: Feishin and Jellium Desktop (Jellyfin clients)

**Ask** (multiSelect): Feishin, the music player for Jellyfin and Navidrome · Jellium Desktop,
the Jellyfin video client. If they want other apps too, install them the same way.

Choose by architecture:
- **x86_64:** use the AUR packages where they exist: `omarchy pkg aur add feishin-bin` and
  `omarchy pkg aur add jellium-desktop-bin`. Check the names with `yay -Si` first.
- **aarch64:** most AUR `-bin` packages are x86_64-only. Check `yay -Si <pkg>` for
  `Architecture`, and use the **arm64/aarch64 AppImage** from the project's releases instead.
- **AppImage route** (either architecture, or whenever there's no package): download the
  AppImage for this architecture into `~/Applications/` and `chmod +x` it. Make sure `fuse2` is
  installed. Then write a `.desktop` launcher in `~/.local/share/applications/` with `Exec`,
  `Icon` and `StartupWMClass`, extracting the icon with `--appimage-extract`, and run
  `update-desktop-database ~/.local/share/applications`.

Sources:
- Feishin: <https://github.com/jeffvli/feishin/releases> (assets `Feishin-linux-arm64.AppImage`
  or the x86_64 one), `StartupWMClass=Feishin`
- Jellium Desktop: <https://github.com/andrewrabert/jellium-desktop> (releases, or its
  `build-linux-appimage` CI artifacts for aarch64), `StartupWMClass=net.nullsum.JelliumDesktop`

### 6b. Vulkan fix for wgpu apps (only when needed)

Some development Mesa drivers report Vulkan `conformanceVersion` 0.0.0.0. Some Asahi/Apple
Silicon builds do this, and wgpu apps such as Jellium Desktop then hide the GPU and fail with
**"no usable adapter"**. Only apply this fix if section 0 showed `conformanceVersion 0.0.0.0`,
or an app shows that error. A user-local Vulkan layer reports 1.3.0.0 instead:

```bash
L=~/.local/share/vk-conformance-fix; mkdir -p $L
sudo pacman -S --needed gcc vulkan-headers
gcc -O2 -shared -fPIC -fvisibility=hidden -Wall -o $L/libconformance_layer.so files/vk-conformance-fix/conformance_layer.c
sed "s#__LAYER_DIR__#$L#" files/vk-conformance-fix/conformance_layer.json > $L/conformance_layer.json
install -Dm755 files/vk-conformance-fix/wrapper.sh ~/.local/bin/jellium-desktop   # edit APP= inside if needed
```

Then point the app's `.desktop` `Exec=` at `~/.local/bin/jellium-desktop`. The layer only loads
for apps launched through a wrapper like this. For another wgpu app, copy the wrapper and
change `APP=`. A later Mesa update may fix the driver, so check again before applying this.

### 7. NetBird VPN client

**Ask:** NetBird cloud (app.netbird.io), signing in with their account *(Recommended, Sam's)* ·
a self-hosted NetBird server (ask for the management URL and pass it with
`netbird up --management-url <url>`).

Sam reaches their homelab through NetBird. On Sam's dashboard, their account adds new peers to its
groups automatically, so all a new machine needs is the client and a sign-in:

```bash
omarchy pkg aur add netbird-bin
sudo netbird service install    # use this rather than the package's netbird@.service (socket path mismatch)
sudo netbird service start
netbird up                      # finish the sign-in in the browser
netbird status
```

The user has to run the `sudo` steps and the browser sign-in. Don't change anything in the
NetBird dashboard.

### Left out on purpose

- **Hyprland crash diagnosis**: that was a one-off investigation, with nothing to replicate.

### When you're done

Give the user a short table of what was applied, with the choices they made, and what was
skipped. List what they need to test by hand: swipes, browser shortcuts, where apps open, and
watching an intro play. Tell them they can re-run this guide any time to add a part they
skipped. Save a memory note on how the theme
and `intro.py` are set up, so later sessions can animate new wallpapers the same way.

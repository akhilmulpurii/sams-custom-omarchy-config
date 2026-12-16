# Omarchy setup: replication guide

This folder rebuilds my Omarchy customizations on another machine. It's written for
**Claude Code on the new machine**: copy this whole `omarchy-replicate/` folder over, `cd` into
it, start `claude`, and say:

> Follow README.md in this folder to replicate my Omarchy setup.

Everything in `files/` is a working copy from the original machine. Paths below are relative
to this folder.

---

## Instructions for Claude

You're setting up a fresh Omarchy machine to match the user's other one. Use the `omarchy`
skill for config work and `omarchy-make-theme` for the theme. Rules:

- **Back up before editing**: copy any file you change to `<file>.bak.<timestamp>`.
- **Don't touch Mac-specific keybindings.** The original machine had Cmd→Ctrl remaps
  (Super+Z/R/N/P/B and browser-aware Super+W/T/F/L). They were intentionally left out: this
  machine uses a normal PC keyboard. Leave `~/.config/hypr/bindings.lua` at Omarchy defaults.
- **Check the architecture first** (`uname -m`). The original was an aarch64 Apple Silicon
  laptop on Asahi. This one is most likely x86_64, so use normal x86_64 packages and skip
  anything Asahi-specific (see section 7).
- After every Hyprland change, run `hyprctl reload` and check `hyprctl configerrors`.
- **Ask the user before starting section 4** (the theme). See that section for what to ask.

### 1. Touchpad natural scroll

Append `files/hypr/input-scroll.lua` to `~/.config/hypr/input.lua`. This only affects the
touchpad. Skip it if the machine has no touchpad, or if Omarchy already enables it.

### 2. Trackpad gestures

Append `files/hypr/input-gestures.lua` to `~/.config/hypr/input.lua`, after the scroll block.
The result should be:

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

Copy `files/hypr/workspaces.lua` to `~/.config/hypr/workspaces.lua`, then add this as the
**last line** of `~/.config/hypr/hyprland.lua`, so it sees every float rule loaded before it:

```lua
-- Which workspace each kind of app opens on. Keep this last, so it sees every
-- float rule above it.
require("hypr.workspaces")
```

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

**Ask the user first** (use AskUserQuestion, or ask in chat):
1. The path of the folder that holds their wallpapers, for example `~/Pictures/<something>`.
2. What to call the theme. Suggest a name based on what the pictures show.

Then build it the same way the original "Dune Ghibli" theme was built. The original's palette
and animation script are in `files/theme-reference/` as worked examples. **Don't reuse the
scene functions or the palette as they are**: the pictures will be different.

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

**d. Animate every wallpaper.** Each one gets a **10-second one-shot intro, with no loop**, in
`backgrounds/intros/<same-stem>.mp4`. Omarchy plays it at login, when the theme is applied and
when the wallpaper changes, then leaves the still on screen. Don't make `loops/` clips: the
user didn't want animation running all the time, because of the battery drain.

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

### 5. Stock app icons

```bash
omarchy icons set Original
```

This replaces the "Papercraft" set, which recolours icons to match the theme. Restart the
shell with `omarchy restart shell` if the dock or launcher still shows the old icons.

### 6. Apps: Feishin and Jellium Desktop (Jellyfin clients)

On x86_64, prefer the AUR packages: `omarchy pkg aur add feishin-bin` and
`omarchy pkg aur add jellium-desktop-bin`. Check the names with `yay -Si` first. If a package
is missing, download the x86_64 AppImage into `~/Applications/`, `chmod +x` it and write a
`.desktop` launcher in `~/.local/share/applications/`. The originals:
- Feishin: <https://github.com/jeffvli/feishin/releases>, `StartupWMClass=Feishin`
- Jellium Desktop: <https://github.com/andrewrabert/jellium-desktop>,
  `StartupWMClass=net.nullsum.JelliumDesktop`

### 7. NetBird VPN client (optional; ask the user)

The user reaches their homelab through NetBird (app.netbird.io). On the dashboard, the user's
account adds new peers to its groups automatically, so on this machine all that's needed is to
install the client and sign in:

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

- **Mac keybindings** (`bindings.lua`): not wanted on this machine.
- **Asahi/aarch64 workarounds**: arm64 AppImages, and a user-local Vulkan layer
  (`VK_LAYER_LOCAL_conformance_fix`) that worked around a dev GPU driver reporting
  conformance 0.0.0.0. Neither applies to a normal x86_64 GPU.
- **Hyprland crash diagnosis**: that was a one-off investigation, with nothing to replicate.

### When you're done

Give the user a short table of what was applied, and list what they need to test by hand:
swipes, browser workspaces, and watching an intro play. Save a memory note on how the theme
and `intro.py` are set up, so later sessions can animate new wallpapers the same way.

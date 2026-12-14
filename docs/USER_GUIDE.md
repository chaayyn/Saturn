# Saturn user guide

This guide walks through every screen of Saturn and how to use it. Screenshots come from an isolated GNOME session with made-up demo data. Labels are given as they appear in the English interface, Saturn's default language.

Back to the [README](../README.md) · Technical details: [modules](MODULES.md), [architecture](ARCHITECTURE.md)

**Contents**

1. [Getting started](#getting-started)
2. [Top bar menu](#top-bar-menu)
3. [The island](#the-island)
4. [Command bar](#command-bar)
5. [Clipboard](#clipboard)
6. [Shelf](#shelf) and [scratchpad](#scratchpad)
7. [AI agents](#ai-agents)
8. [System monitor, network and alerts](#system-monitor-network-and-alerts)
9. [Sound](#sound)
10. [Timer and calendar](#timer-and-calendar)
11. [Capture, recording and media](#capture-recording-and-media)
12. [Windows (GNOME)](#windows-gnome)
13. [Radial menu (GNOME)](#radial-menu-gnome)
14. [Displays](#displays)
15. [Keyboard and mouse](#keyboard-and-mouse)
16. [Quick toggles, keep awake, cleaning mode, colour picker](#quick-toggles-keep-awake-cleaning-mode-colour-picker)
17. [Apps, cleaner and ports](#apps-cleaner-and-ports)
18. [Settings](#settings), [profiles and backup](#starter-profiles-and-backup)
19. [Command line](#command-line)
20. [Troubleshooting](#troubleshooting)

## Getting started

After `./scripts/install.sh`:

- **GNOME**: log out and back in once. The Saturn planet appears in the top bar and the daemon starts on its own the first time it is needed. Saturn also appears in the application list, where it opens the settings.
- **Other desktops**: Saturn starts with your session and shows a tray icon. On Sway and Hyprland, add `exec saturn --background` to the compositor configuration.

Every feature is a module. Open **Settings** › **Features** to turn modules on or off: a disabled module is not loaded at all and its buttons disappear everywhere.

When GNOME still runs an older copy of the extension after an update, Saturn says so (notification, settings banner and a line in the menu) and asks you to log in again.

## Top bar menu

Click the planet in the top bar (or the tray icon on other desktops). The row of icons under the logo switches between sections; a tab exists only if one of its modules is running. **Settings** opens the settings, **Quit** stops Saturn.

<p>
  <img src="screenshots/menu-quick-toggles.png" width="260" alt="Quick toggles tab">
  <img src="screenshots/menu-sound.png" width="260" alt="Sound tab">
  <img src="screenshots/menu-system.png" width="260" alt="System tab">
</p>

| Tab | Contents |
|---|---|
| Moon | Keep awake: big button, durations, countdown |
| Sun | Screen and keyboard brightness (only when the hardware allows it) |
| Speaker | Volume, outputs, now playing, per-app mixer, microphone |
| Chip | System monitor and temperatures |
| Clock / calendar | Timer and stopwatch, upcoming events |
| Robot | AI agents |
| Clipboard | Recent copies, history, plain paste, snippets |
| Window | Window layouts (GNOME) |
| Wrench | Tools: colour picker, capture, text, cleaning, mirror, scratchpad |
| Toggles | Quick toggles |

<p>
  <img src="screenshots/menu-clipboard.png" width="260" alt="Clipboard tab">
  <img src="screenshots/menu-timer.png" width="260" alt="Timer tab">
  <img src="screenshots/menu-tools.png" width="260" alt="Tools tab">
</p>

The top bar can also show live values next to the planet (CPU, memory, network, battery, running timer, busy agents). Choose them in **Settings › Menu bar**.

## The island

The island drops down from the top centre of the screen. On GNOME, hover or click the small handle under the clock, or press `Super+Shift+I`. On other desktops, run `saturn --island` (bind it to a key); it docks at the top with LayerShellQt when installed.

<img src="screenshots/island-home.png" width="480" alt="Island home page">

The home page has volume and brightness sliders, the track that is playing, and tiles. Round buttons around the island open pages or run tools. Move the pointer away or click elsewhere to close it.

You choose what goes where in **Settings › Island**: add an item with **+**, drag the round buttons around the island, and resize tiles with the handle. An item whose module is off disappears, and comes back in its place when the module returns.

### Quick panel and tools

<p>
  <img src="screenshots/island-quick-panel.png" width="420" alt="Quick panel">
  <img src="screenshots/island-tools.png" width="420" alt="Tools grid">
</p>

The **quick panel** lists every command, page and tool, with its shortcut. The magnifier filters the list as you type and `Enter` runs the first match. The **tools grid** gathers one-click actions: command bar, clipboard, keep awake, mute, next output, timer, mirror, colour picker, captures, cleaning, scratchpad, plain paste and quick toggles.

### Pages

<p>
  <img src="screenshots/island-mixer.png" width="420" alt="Mixer page">
  <img src="screenshots/island-timer.png" width="420" alt="Timer page">
</p>
<p>
  <img src="screenshots/island-calendar.png" width="420" alt="Calendar page">
  <img src="screenshots/island-monitor.png" width="420" alt="Monitor page">
</p>
<p>
  <img src="screenshots/island-clipboard.png" width="420" alt="Clipboard page">
</p>

Each page mirrors a menu section in a wider layout: mixer, timer, calendar, system monitor, clipboard, AI agents, mirror, network, temperatures and windows.

## Command bar

Press `Super+Shift+K` (or `saturn --command`) and type.

<p>
  <img src="screenshots/command-bar-calc.png" width="420" alt="Command bar computing a percentage">
  <img src="screenshots/command-bar-convert.png" width="420" alt="Command bar converting units">
</p>

It searches applications, open windows (GNOME), files by name, clipboard history, snippets and Saturn's own commands, and it understands:

- maths: `20% of 150`, `sqrt(2)`
- conversions: `10 km in miles`, `255 in hex`
- timers: `timer 10 tea` starts a 10-minute timer named “tea”

French words work too, whatever the interface language (`20% de 150`, `10 km en miles`, `minuteur 10 thé`).

`Enter` opens or copies the selected result, `Ctrl+Enter` opens its folder (or copies a snippet), `Escape` closes. The file index lives in memory only while you use the bar. **Settings › Command bar** sets the folders to search.

## Clipboard

<img src="screenshots/clipboard-history.png" width="600" alt="Clipboard history window">

- **History** (off by default, turn on **Clipboard**): `Super+Shift+V` opens the window. Type to search, `↑` `↓` to move, `Enter` to copy back, `Ctrl+P` to pin, `Ctrl+Delete` to delete. Pinned items are never pruned.
- **Never stored**: anything a password manager marks as secret, private keys, GitHub/GitLab/Slack tokens, AWS, Google and Stripe keys, `sk-…` API keys and JWTs.
- **Paste as plain text**: `Super+Alt+V` pastes without formatting, then puts the original clipboard back.
- **Auto clear**: empties the system clipboard after a delay, on lock and before sleep. The history is kept.
- **Copied image to PNG**: `Super+Alt+I` saves the image in the clipboard as a PNG file in **Pictures › Pasted images** (folder in **Settings › Paste as plain text**).
- **Clean URL**: removes tracking parameters (`utm_*`, `fbclid`, `gclid`, `si`…) from copied links, with your own lists of parameters to remove or keep.
- **Snippets**: texts with an abbreviation and `{date}`, `{heure}` (time) and `{jour}` (day) placeholders. Insert them from the command bar or the clipboard tab; Saturn pastes them and restores your clipboard.

## Shelf

<img src="screenshots/shelf.png" width="320" alt="Shelf holding a note, two files and a link">

The shelf holds files, text and links between two drag-and-drops. Open it with `Super+Shift+F` or from the island; on GNOME it also appears on its own when you drag something against the **right edge of the screen**, and goes away again if you drop nothing. Drag items back out to any app, or hover one to copy it, open it, show it in its folder or remove it. Files are kept by their path, never copied; a file moved since shows as missing.

## Scratchpad

<img src="screenshots/scratchpad.png" width="640" alt="Scratchpad with editor and Markdown preview">

`Super+Shift+N` opens quick notes in tabs, saved as you type. The first line is the tab title. **Edit**, **Both** and **Preview** switch views; the preview renders Markdown. `Ctrl+N` new note, `Ctrl+E` toggle preview, `Ctrl+Tab` next note. **Export .md** writes the note to `~/Documents/Saturn` without overwriting existing files.

## AI agents

<img src="screenshots/island-ai-agents.png" width="560" alt="AI agents dashboard">

The AI agents page of the island is a dashboard for Claude Code, Codex and Gemini CLI, built from their local files only:

- **Period** at the top: today (`Aujourd'hui`), 7 days, 30 days.
- **One card per tool**, with the icon of the installed application. When the tool writes its limits to disk (Codex), the card shows the weekly window, the time until reset and how much is left. Otherwise it shows tokens and replies for the period, and says that the limit is not available locally.
- **Spending**: what these tokens would cost through the API, how many tokens there were and the share served from the cache. It is an estimate from a dated public price table (in `saturn/modules/agents/pricing.py`), not a bill: subscriptions are not billed per token. Models missing from the table are not priced, and the card says which tools are left out.
- **Running**: each tool with its running tasks or last activity.
- **Trend**: a bar chart by hour today, by day over 7 or 30 days.

The menu tab lists running sessions with their elapsed time. Saturn can notify you when a long task finishes (**Settings › AI agents**). It never opens credential files and never keeps conversation text.

## System monitor, network and alerts

- **Monitor**: CPU, GPU (AMD), memory, battery, network, disk and power. It samples only while a page is open.
- **Temperatures**: every sensor and fan the kernel exposes, one line per chip.
- **Network**: live throughput, network name, IPv4/IPv6 addresses and gateway, each copied with one click. No request is sent.
- **Alerts** (off by default): sustained CPU load, temperature, memory, disk space, low or full battery. A threshold must hold for a while, and an alert comes back only after things return to normal or after an hour.
- **Bluetooth during sleep** (`Bluetooth en veille`, off by default): when the computer goes to sleep, Saturn turns off the Bluetooth adapters that were on, and turns those same adapters back on at wake-up. An adapter you had turned off stays off. It needs BlueZ, the usual Bluetooth service on Linux.

## Sound

<img src="screenshots/settings-sound.png" width="600" alt="Sound settings with outputs, mixer and microphone">

- Master volume and output choice; `Super+Shift+O` switches to the next output.
- **Mixer**: each app's volume, boosted up to 200 % (the bar turns orange past 100 %), and its own output (**Default** = default output).
- **Microphone**: level, default input, and a preferred microphone taken back as soon as it is plugged in.
- **Media**: controls and artwork for any MPRIS player. Online artwork (Spotify and others) is off until you allow it in **Settings › Media**; without artwork, the player's icon is shown.

Works with PipeWire (`wpctl`, `pw-dump`) or PulseAudio (`pactl`).

## Timer and calendar

- **Timer and stopwatch**: presets, ±1 minute, pause, laps; a notification at the end. The timer survives a daemon restart and keeps time through sleep.
- **Calendar** (read only): ongoing and upcoming events from GNOME calendars (evolution-data-server, including online accounts) or from `.ics` files, with repeats, exceptions and time zones.

## Capture, recording and media

- **Capture**: `Super+Shift+S` for an area, or window and full screen from the tools. Captures are copied and saved (folder in settings). On X11, the screen freezes under a dark veil: drag an area (Enter takes the whole screen), or click a window; Escape or a right click cancels.
- **Copy text from the screen**: `Super+Shift+T`, then draw an area. Recognition runs on your computer with Tesseract (`tesseract-ocr` plus a language pack); the text is copied and shown in a notification.
- **Mirror**: a camera preview in the island before a call. Capture runs in a separate process that stops when the page closes.

### Capture editor and pinned images

<img src="screenshots/capture-editor.png" width="620" alt="Capture editor with a frame, an arrow, text and a blurred area">

Turn on **Open the editor after a screenshot** in **Settings › Screenshot**, or use **Annotate the capture** in the island to reopen the last one. Pick a tool and drag on the image: **Arrow**, **Box**, **Text** (click, type, `Enter`), **Blur** (pixelates an area so text can no longer be read), **Mask** (black box) and **Crop**. Four colours, `Ctrl+Z` to undo. Then **Copy** (`Ctrl+C`), **Save** (`Ctrl+S`, saved as “… annotated.png” next to the original, never over it) or **Pin** (`Ctrl+P`).

A pinned image floats above every window and on every workspace: drag it around, scroll to change its opacity, double-click or press `Escape` to remove it.

### Screen recording (GNOME)

<img src="screenshots/recording-indicator.png" width="500" alt="Red recording indicator with the elapsed time in the top bar">

`Super+Shift+R` records the whole screen; **Record an area** in the island lets you draw an area first. A red pill with the elapsed time appears in the top bar: click it, or press `Super+Shift+R` again, to stop. The image comes from GNOME's own screen recorder; the system sound and the microphone (each can be turned off) are recorded separately and end up on **separate tracks** of an MKV file, so you can mute or adjust one in any video editor. Optionally, a GIF of the first 30 seconds is made too. Files go to **Videos › Screen recordings** by default.

Other desktops: not yet; Saturn says so instead of failing silently.

### Media tools

<img src="screenshots/media-tools.png" width="520" alt="Media tools window, video tab">

**Media tools** (island or quick panel, or `saturn --open media`) works on your computer only:

- **Video**: trim between two times, compress (**Light** 1080p, **Medium** 720p, **Strong** 480p) or make a GIF. **Latest recording** picks your last screen recording.
- **Images**: convert a batch to JPEG, PNG or WebP with an optional maximum width, or add a text **watermark** in a corner or the centre.

Drop files on the window or use **Choose**. Results are saved next to the originals with a suffix (“trimmed”, “compressed”, “resized”, “watermark”, in the interface language); originals are never replaced. One job runs at a time.

## Windows (GNOME)

### Dock previews

<img src="screenshots/dock-preview.png" width="420" alt="Window previews above a dock icon">

Hover an app's icon in the dock: after a short pause, its windows appear as live thumbnails, from **every workspace** (a label says which one, or that the window is minimised). Click a thumbnail to switch to it; hover it for buttons to **minimise**, put it on the **left** or **right half**, **maximise** or **close** it. The buttons in the header add the app to the protected list (shield) or to the quit-on-close list (power).

It works with any dock built on GNOME's dash: Dash to Dock, Dash2Dock and others. The dash inside the Activities overview is left alone, since the overview already shows every window. Saturn never changes another extension's settings. If Dash to Dock also shows its own previews, the Windows settings page says so and you choose which to keep.

### Clicking the active app

**Settings › Windows › Click on the active app in the dock** (off by default) changes what a click on the icon of the app you are using does: **minimise its window**, **minimise all its windows** here, or **switch to its next window**. Clicks on other apps, middle clicks and clicks with Shift or Ctrl keep the dock's own behaviour.

### Protection against Ctrl+Q and Ctrl+W

Off by default. Choose **Press twice** or **Hold down** and add apps to the protected list (from the dock preview, or by their ID such as `firefox-esr`). While a protected app has the focus, Saturn holds back its Ctrl+Q (and Ctrl+W if you tick it) and shows a hint; press again within 1.5 s, or keep holding Ctrl+Q, to go ahead. Other apps never see a difference: the shortcuts are only taken while a protected app is focused. Ctrl+W always uses the double press, since holding it would close several tabs. A “use an extra key” mode is not offered: on Wayland a held modifier reaches the app with the key, so Saturn cannot turn Ctrl+Shift+Q into a clean Ctrl+Q.

### Quit when the last window closes

For apps that otherwise keep running in the background (chat apps, music players…), add them to **Quit when the last window closes**. When their last window closes, Saturn waits 1.5 s, then asks the app to quit through its own quit action, or sends it a normal termination signal. It never force-kills.

### Workspaces and maximise

- **Fixed workspaces** (off by default) keeps a fixed number of workspaces in a fixed order, instead of GNOME removing empty ones. Your previous GNOME setting comes back when you turn it off or quit Saturn.
- Maximise already fills the screen without creating a new workspace on GNOME, and GNOME never reorders workspaces by recent use, so Saturn adds nothing there.

### Layouts and switcher

- **Window switcher**: `Super+Shift+W` shows live previews; type to filter, `Enter` to switch.
- **Layouts**: `Ctrl+Super` with the arrows (halves, maximise, centre), `U I J K` (quarters), `E R T` (thirds), `Backspace` (restore the previous position) and `N` (next display). The same layouts are in the menu and the island.
- **Snapping** (off by default, so it does not fight with other tiling extensions): drag a window to a screen edge; or pick a **key to hold** (Ctrl, Shift or Super): while you drag with that key held, the window snaps to the zone under the pointer (left or right third of the screen for halves, corners for quarters, top for maximise). Moving windows with `Super` + drag works too.

## Radial menu (GNOME)

<p>
  <img src="screenshots/radial-menu.png" width="300" alt="Radial menu around the pointer, with a terminal, a colour picker, a keyboard shortcut and the dark theme">
  <img src="screenshots/settings-radial.png" width="480" alt="Radial menu settings with two profiles and six items">
</p>

`Super+Shift+A` opens a wheel of up to eight items around the pointer. Point at an item and click, or keep `Super` held after the shortcut and release it over the item. Keys `1` to `8` pick an item, the arrows move between them, `Tab` switches profile and `Esc` closes the wheel.

An item can be an app, a file or folder, a link (`http`, `https`, `mailto`), a keyboard shortcut typed into the app in front (for example `<Control><Shift>t`), or a Saturn tool (area capture, colour picker, scratchpad, shelf, dark theme…).

**Settings › Radial menu** edits the wheels. The first profile is the default one; each other profile can be tied to apps, and opens when one of them is in front (a “Writing” wheel for your text editor, for instance). Items can be renamed, moved and removed, and **Restore the original wheel** brings back the default wheel after a confirmation. The radial menu needs GNOME Shell: on other desktops its page says so.

## Displays

<img src="screenshots/settings-displays.png" width="560" alt="Displays settings with three screens, each with its own brightness method">

**Settings › Displays** lists every connected display with a brightness slider and a name field. The **Display** section of the menu and of the island gets one slider per external display, under the name you gave it. Saturn picks, per display:

- the **built-in backlight** for a laptop screen;
- **DDC/CI** for an external monitor that accepts it: the monitor's own backlight changes, as with its buttons. It needs `ddcutil` and access to the I²C bus (`sudo apt install ddcutil`, then add yourself to the `i2c` group and log in again). It can be turned off with **Use DDC/CI**;
- otherwise **software dimming**: on GNOME, a dark veil over that display (clicks go through it; it also appears in screenshots); on X11, a gamma change with `xrandr`. The panel's own light stays the same, so this saves no power. Software dimming never goes below 30 %, and it is removed when you turn the feature off or quit Saturn.

## Keyboard and mouse

<p>
  <img src="screenshots/settings-mouse.png" width="420" alt="Mouse settings: natural scrolling, no acceleration, slow pointer">
  <img src="screenshots/settings-keyboard.png" width="420" alt="Keyboard settings: 100 ms debounce, Caps Lock as Super, a lone Super press opens the command bar">
</p>

Both features are off by default, and once on, every setting starts at **System** (leave the system's choice). Saturn writes down the original value before changing anything; it comes back when you pick **System** again, turn the feature off or quit Saturn, and even at the next start after a crash. If you changed the same setting elsewhere in the meantime (GNOME Settings, Tweaks), your newer choice is kept.

**Mouse**, category **Keyboard and mouse**:

- **Mouse scroll direction**: natural or classic scrolling for the mouse; the touchpad keeps its own.
- **Pointer acceleration**: off (the pointer always travels the same distance for the same movement) or adaptive. **Pointer speed**: from very slow to very fast.
- **Middle click with left + right**: pressing both buttons together makes a middle click. **Paste the selection with middle click**: turns the Linux primary paste on or off (GNOME only).
- **Scroll while holding a button**: hold a side button (or the middle button) and move the mouse to scroll; a short press stays a normal click.

These go through GNOME's settings, or `swaymsg` / `hyprctl` on Sway and Hyprland (until the compositor reloads its configuration). On KDE and other desktops, use the desktop's own mouse settings.

**Keyboard**, GNOME only:

- **Key debounce**: a second press of the same key within 50 to 500 ms is ignored, for a keyboard that doubles letters. It is GNOME's bounce keys accessibility feature, so its icon shows in the top bar while it is on.
- **Extra Super key**: Caps Lock, Menu, right Ctrl or right Alt becomes an extra Super key, through a keyboard (xkb) option added next to yours. Right Alt is AltGr on many layouts: with it, characters such as @, # or € can no longer be typed. If one of your options already uses that key (for example Caps Lock as Escape), nothing is changed and the page says so; turn on **Replace a conflicting keyboard option** to set yours aside while the feature is on.
- **Pressing Super alone**: what a lone Super press does: GNOME's overview (unchanged), the app grid, Saturn's command bar, the island, the radial menu, or nothing. It applies to every Super key, since GNOME does not say which one was pressed. If another extension also reacts to a lone Super press, Saturn leaves both alone and says so.

What Saturn does not do, and why:

- **Other actions for side buttons**, and a **filter for unwanted double clicks**: on Wayland, GNOME hands the click to the app even when an extension sees it first, so Saturn could only add an action, not replace one. That takes a system service with access to the input devices, such as `input-remapper`. Very fast button bounces are already filtered by libinput.
- **Smooth, linear scrolling for the mouse wheel**: neither GNOME nor libinput offers it. Faking it would mean turning each wheel notch into a stream of touchpad-like events, which changes how apps read the wheel (zoom with Ctrl, lists, games) and adds delay. Some apps have their own setting (Firefox: **Use smooth scrolling**).

## Quick toggles, keep awake, cleaning mode, colour picker

- **Quick toggles**: dark theme, do not disturb, night light, mute microphone, lock, empty the trash (asks twice), eject removable disks. Only the toggles your desktop supports are shown.
- **Keep awake** (**Stay awake** on the island tile): blocks sleep for 15 min to 5 h or until you stop it, optionally keeps the screen on, ignores the lid, stops below a battery threshold. The planet turns gold while active.

  <img src="screenshots/settings-keep-awake.png" width="560" alt="Keep awake settings">
- **Cleaning mode** (`Mode nettoyage`): a black veil that blocks the keyboard (and optionally the mouse) while you wipe the screen and keys. Hold the button for 1.5 s or wait for the timer to exit.
- **Colour picker**: `Super+Shift+C`, then click anywhere (on X11, a magnifier shows the pixels and the colour under the pointer). The colour is copied as HEX, RGB or HSL and added to a swatch history.

## Apps, cleaner and ports

- **Applications**: updates already known to apt and Flatpak (no network refresh), and uninstall for apt, Flatpak and Snap with the list of what would go. Packages the system needs are refused.
- **Cleaner**: known caches (closed browsers, thumbnails, pip…) with their size, and system clean-ups.
- **Ports**: programs listening on the network, which addresses can reach them, and a button to stop one of your own programs.

Nothing happens without confirmation, and anything that needs `sudo` opens in a terminal where you can read the command first. Saturn never raises its own privileges.

## Settings

<p>
  <img src="screenshots/settings-features.png" width="420" alt="Features page">
  <img src="screenshots/settings-island-editor.png" width="420" alt="Island editor">
</p>

- The sidebar groups pages (**Essentials**, **Utilities**, **Sound**…) and can be collapsed. The search box finds pages and individual settings, ignoring accents.
- **Features** turns modules on and off, grouped by category, with a search field. A module that misses a dependency says which package to install, and **Command** copies the matching `sudo apt install` command (Saturn never runs it).
- **Island** is a visual editor for the island layout.
- **Keyboard shortcuts** lists all of Saturn's keyboard shortcuts in one place, with a search field (see below).
- **General › Language** chooses the language of the whole interface: menu, island, settings, windows, notifications. English is the default, also on a system in another language; each language is listed in its own language. The change applies at once, without restarting Saturn or logging out, and is saved with your settings. Numbers, sizes, dates and times follow the language (“1.5 MB” and “2 days ago” in English, “1,5 Mo” and “il y a 2 jours” in French).
- Each feature has its own page, like the AI agents page below.

<img src="screenshots/settings-ai-agents.png" width="560" alt="AI agents settings">

### Keyboard shortcuts

<p>
  <img src="screenshots/settings-shortcuts.png" width="420" alt="Keyboard shortcuts page filtered on capture: Super+Shift+W for capture a window is flagged as already used by the window switcher">
  <img src="screenshots/settings-shortcut-conflict.png" width="420" alt="Keep awake page with its shortcut row: Super+L is flagged as already used by GNOME to lock the screen">
</p>

Every feature that has a shortcut shows a **Shortcut** row on its page; **Keyboard shortcuts** gathers them all, grouped by feature, with a search field (by name, feature, key or command).

- **Click the combination**, then press the new one. `Esc` cancels, `Backspace` leaves no shortcut. A combination needs Super, Ctrl or Alt, so a plain letter never stops working in your apps. While you type it, Saturn's own shortcuts step aside so the keys reach the field.
- **Clear** removes the shortcut, **Default** puts the default back.
- **Conflicts**: Saturn checks the combination against its other shortcuts, GNOME's (window manager, shell, media keys, your custom shortcuts) and those of your other enabled extensions, and shows who already uses it in red. Nothing is changed for you: pick another combination or change the other one.
- On GNOME the change applies at once, without logging out (it is copied to the extension's GSettings key, which GNOME follows). Changed shortcuts are saved with Saturn's settings and included in exported profiles.
- Capture a window, capture the whole screen, record an area, keep awake and cleaning mode have a shortcut too, **empty at first** so they never take a combination you already use.
- **Other desktops**: Saturn cannot register a global shortcut there. Each row shows the command to bind in the desktop's keyboard settings, with a **Copy** button.

### Starter profiles and backup

<img src="screenshots/settings-features-preset.png" width="560" alt="Creative profile previewed: the list of features it would turn off, with Apply and Cancel">

At the top of **Features**:

- **Starting profiles**: **Essentials** (menu, island, sound, display, command bar), **Development** (adds AI agents, ports, scratchpad, snippets, windows, capture…), **Creative** (adds capture and its editor, screen recording, media tools, colour picker, camera mirror, shelf) and **Everything** (everything on by default). Clicking one shows what would change; nothing happens until you press **Apply**. A profile only touches features that are on by default: those that change a usual behaviour (clipboard clearing, Bluetooth during sleep…) stay as you left them.
- **Settings backup**: **Export…** writes a readable JSON file with the state of each feature and only the settings you changed, to keep with your dotfiles. It holds no history, notes or other data. **Import…** checks the file, shows what would change and what is skipped (unknown feature, refused value, missing package), and applies it only after you confirm.

## Command line

`saturn` opens the interface, or forwards the request to the running instance:

| Command | Effect |
|---|---|
| `saturn --background` | Start without opening anything (used by autostart) |
| `saturn --island` | Open or close the island (outside GNOME) |
| `saturn --command` | Command bar |
| `saturn --clipboard` | Clipboard history |
| `saturn --scratchpad` | Scratchpad |
| `saturn --settings [module]` | Settings, optionally on a module's page |
| `saturn --panel` | Quick panel |
| `saturn --clean` | Cleaning mode |
| `saturn --pick` | Colour picker |
| `saturn --open shelf` / `media` / `editor IMAGE` | Shelf, media tools, capture editor |
| `saturn --paste-plain` | Paste as plain text |
| `saturn --action ID` | Run a quick toggle (`dark_theme`, `dnd`, `night_light`, `mic_mute`, `lock`, `eject`) |
| `saturn --call MODULE.ACTION` | Call a module action without parameters, e.g. `audio.next_output` |
| `saturn --export-settings FILE` | Export features and changed settings to a JSON file (`-` prints it) |
| `saturn --import-settings FILE [--yes]` | Show what the file would change, then apply it after confirmation (`--yes` skips the question) |

`saturnd --replace` restarts the daemon in place of a running one.

## Troubleshooting

- **Nothing in the top bar on GNOME**: log out and back in after installing or updating. If the planet is still missing, run `gnome-extensions enable saturn@chaayyn.github.com`.
- **“The daemon isn't running”**: use the button to start it, or run `saturnd`. Its log is in `~/.local/state/saturn/saturnd.log`.
- **A feature is greyed out**: its page lists the missing package or the desktop limitation.
- **Animations**: they follow GNOME's animation setting; `SATURN_REDUCED_MOTION=1` turns them off elsewhere.

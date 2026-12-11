# MangoHud Panel 0.3.1

**English** · [Español](README.es.md)

Visual editor for the classic MangoHud configuration format, compatible with 0.8.4.
An independent Linux desktop application; not an official MangoHud project.

![MangoHud Panel in English](docs/screenshot-en.png)

## Screenshots

### Real Vulkan preview with vkcube

MangoHud running over vkcube. This capture shows only the preview window, with
a customized HUD with live GPU/CPU metrics, memory, graphs and FPS. The displayed
values belong to that session; they are not a performance benchmark or the default preset.

![Real MangoHud overlay on vkcube](docs/vulkan-live-preview.png)

### Metrics

Choose which metrics to display. The embedded preview uses sample data.

![Metrics selection and embedded preview](docs/metrics-en.png)

### Layout

Reorder HUD blocks and adjust the position, columns and spacing.

![Layout controls and block order](docs/layout-en.png)

## Requirements and installation

Python 3.10 or newer and PySide6 (QtCore, QtGui and QtWidgets) are required.
MangoHud 0.8.4 is the configuration target. Real previews additionally need
`mangohud` and either `glxgears` (default, OpenGL) or `vkcube` (Vulkan).
Editing files and using the built-in mockup do not require a running game.

On Arch Linux / CachyOS, the native packages used for development are:

```sh
sudo pacman -S python pyside6 mangohud mesa-utils vulkan-tools
```

On other distributions, install Python, PySide6 and the preview tools from your
distribution's repositories; package names may differ. They have not been tested
on other distributions yet.

Download and extract **Code → Download ZIP**, or clone with Git:

```sh
git clone https://github.com/dejotaerre/mangohud-panel.git
cd mangohud-panel
```

From the downloaded source directory, run as your normal user, **without sudo**:

```sh
python3 install.py install
~/bin/mangohud-panel
```

The installer uses the Python interpreter that runs it. The application is copied
to `$XDG_DATA_HOME/mangohud-panel` (default `~/.local/share/mangohud-panel`), with
a launcher in `~/bin` and a desktop entry in the Games category. No source-directory
path is needed after installation. The installer does not change your shell PATH.

To update, run the same command from the new sources after closing the editor.
Existing installation files are backed up under
`$XDG_DATA_HOME/mangohud-panel-install-backups`. Configuration files are not replaced.

To uninstall, using the source directory:

```sh
python3 install.py uninstall
```

Only unchanged files recorded in the installation manifest are removed. Modified
files, settings, profiles, logs and backups are preserved. Do not use sudo.
For development without installation, run `python3 app.py [configuration.conf]`.

## Editing and profiles

Changes are applied only when you save. Closing, opening another file or reloading
prompts before discarding a modified draft. Full configuration accepts pasted or
manually edited text; controls and the mockup follow those edits. Validation checks
basic syntax and some values, not every MangoHud option or hardware capability.

Save as profile creates a `.conf` file under the MangoHud `profiles` folder. Saving
a profile does **not** activate it globally or assign it to a game. To use one in
Steam, set the game's launch options, replacing the example with its absolute path:

```sh
MANGOHUD_CONFIGFILE="/absolute/path/to/profile.conf" mangohud %command%
```

Gamescope/mangoapp and other launchers may require their own integration. MHP does
not modify Steam launch options. Opening the global configuration and saving edits
there updates the global file; per-game files or environment overrides can supersede it.
Some settings require restarting the game.

The play button launches a real preview from a temporary copy of the current draft.
It does not save or activate the draft. The stop button closes that preview.
The embedded preview is a scaled mockup with sample values, not live telemetry.

## Language

The interface defaults to English and switches to Spanish for a Spanish UI locale.
Locale detection respects `LC_ALL`, `LC_MESSAGES`, `LANG` and the first `LANGUAGE`
preference. `C` and `POSIX` use English. Other languages fall back to English.
The application name remains MangoHud Panel in both languages.

For a one-time language override:

```sh
LC_ALL=C ~/bin/mangohud-panel
LC_ALL=es_UY.UTF-8 LANGUAGE=es ~/bin/mangohud-panel
```

English source messages use `tr()`; Spanish translations live in `locales/es.json`.
Qt standard dialog translations use the Qt `qtbase_es` catalog. Configuration keys,
values, user comments, profile names and paths are never translated.

Controls cover sensors, FPS statistics, frame times, batteries, networking,
Gamescope, fonts, colors, Vulkan presentation, filtering and logging.
Numeric values, colors and shortcuts use preset lists. Custom values already
present in a configuration are preserved when loading it.

Option compatibility was checked against:
- https://github.com/flightlessmango/MangoHud/blob/v0.8.4/src/overlay_params.h
- https://github.com/flightlessmango/MangoHud/blob/v0.8.4/src/overlay_params.cpp
- https://github.com/flightlessmango/MangoHud/blob/v0.8.4/data/MangoHud.conf

Metrics depend on hardware and backend support. Selecting a sensor does not
ensure that a driver exposes it. Options labeled Gamescope require that environment;
the vkcube/glxgears preview does not reproduce them. The built-in mockup uses sample
data and does not reproduce every rendering setting. `vulkan_present_mode` overrides
`vsync` and depends on driver support.

MangoHud Next, `cpu_max_core_load` and `cgroup_mem` are not included.
`benchmark_percentiles` is ignored by the 0.8.4 parser; use FPS statistics
(`fps_metrics`) instead. Adaptive GLX VSync is not offered.
Specialized options without dedicated controls (external commands, traces,
log uploads and the control socket) remain available in Full configuration.

Saving generates a version header and backs up the previous file in a `backups`
folder beside the configuration. Loading, editing and previewing do not apply
changes. The real preview uses a temporary copy with external commands,
automatic logging and upload shortcuts disabled.

Run tests with `QT_QPA_PLATFORM=offscreen python -m unittest discover -v`.

## Suggested profile

Select **Suggested by MangoHud Panel** in the profile selector to try the bundled
layout: three columns, green GPU, blue CPU, pink RAM and GPU/CPU load graphs.
This optional preset contains no personal paths, GPU selection, custom font,
FPS cap, VSync override, application blacklist or custom shortcuts. The HUD starts visible.
Sensor availability still depends on your hardware.

Selecting or previewing it does not write any configuration. **Save** asks for a
profile name and creates your own copy; it never overwrites the bundled preset or
automatically applies it globally. Existing profiles with the same name require
confirmation before replacement. Startup still loads your configuration, or neutral
settings if none exists. Your initial snapshot is unchanged.

## Initial settings

On the first launch, MHP copies the user's current global MangoHud configuration
into `$XDG_CONFIG_HOME/mangohud-panel/initial.conf` (normally
`~/.config/mangohud-panel/initial.conf`). This private snapshot is created once;
subsequent launches, saves and application updates do not replace it.

The source is `$XDG_CONFIG_HOME/MangoHud/MangoHud.conf`, falling back to
`~/.config/MangoHud/MangoHud.conf` when XDG_CONFIG_HOME is unset or relative.
Opening a different file on the command line does not change the snapshot source.
If the global file is absent, MHP captures the bundled neutral settings instead:
basic FPS, CPU/GPU and memory metrics, with no custom GPU selection, keybindings,
FPS cap, VSync override, blacklist. The default log folder is `$XDG_CONFIG_HOME/MangoHud/logs`
(normally `~/.config/MangoHud/logs`), created when saving a configuration that uses it.
Existing configured log folders and initial snapshots remain unchanged. An empty existing file is
preserved as an empty initial configuration.

The Initial settings button restores the snapshot into the current draft only.
Without an existing global configuration, startup displays a draft and creates
MangoHud.conf only when Save is pressed. Read or encoding errors are reported
instead of silently replacing the user's settings with neutral defaults.

## Verification and limitations

Tested locally on CachyOS with Python 3.14.10, PySide6 6.12.1 and MangoHud 0.8.4.
Python 3.10 syntax compatibility is checked; older interpreter/runtime combinations
have not been exercised. Automated tests run offscreen and do not validate actual
GPU rendering, every sensor, or every distribution.

```sh
QT_QPA_PLATFORM=offscreen LC_ALL=C python3 -m unittest discover -v
QT_QPA_PLATFORM=offscreen LC_ALL=es_UY.UTF-8 LANGUAGE=es python3 -m unittest discover -v
```

## License

MIT; see [LICENSE](LICENSE). The license covers this project's code and bundled
artwork. Python, Qt/PySide6, MangoHud and the preview tools are external dependencies
with their own licenses; they are not bundled by the installer.

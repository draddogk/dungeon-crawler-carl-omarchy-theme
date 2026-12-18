# Dungeon Crawler Carl for Omarchy

**Release candidate `v0.1.0-rc.1`.** Tested on Omarchy 4.6.1-1 in a QEMU guest. A fan-made obsidian, amethyst,
and royal-gold theme for Omarchy's native Quickshell desktop. No Waybar or Walker.

The core installer adds only the palette and shell colors, under a different
name from the existing personal theme. A separate, opt-in plugin installer
includes all ten current DCC widgets plus `dcc-shared`. The personal recovery
archive, launcher artwork, vendor QML overrides, and optional wallpaper pack
are not bundled. No automatic activation, package install, sudo, or shell restart.

## Try the core in a disposable Omarchy 4.6.1 session

    bash install.sh --dry-run
    bash install.sh
    bash install.sh
    omarchy theme set dungeon-crawler-carl-omarchy

The second install should report “Already installed. No changes.” The installer
checks the package version and refuses to replace an existing, different theme
folder. It never calls sudo. Run as your normal desktop user. See [release notes](RELEASE_NOTES.md) for verified results and limitations.

To undo: switch to the previous theme from Omarchy's theme picker, then run:

    bash uninstall.sh --dry-run
    bash uninstall.sh

The uninstaller refuses to remove active, locally edited, or unmanaged files.

## Install from GitHub

Download the ZIP and checksum from the [v0.1.0-rc.1 prerelease](https://github.com/draddogk/dungeon-crawler-carl-omarchy-theme/releases/tag/v0.1.0-rc.1), or clone the tagged source below. This command leaves the checkout for review or undo.
It does not pipe a script from a moving branch into the shell. This one-liner installs the palette only; plugin activation remains opt-in by design.

    git clone --depth 1 --branch v0.1.0-rc.1 https://github.com/draddogk/dungeon-crawler-carl-omarchy-theme.git && bash dungeon-crawler-carl-omarchy-theme/install.sh

## Try all ten widgets on a clean Omarchy 4.6.1 test account

Use a clean test login or VM, not the already customized desktop. From this
checkout, after previewing or installing the palette:

    bash plugins.sh enable --dry-run

A stock horizontal Omarchy bar should show **10/10** placements. The preview
will refuse a conflicting custom widget; it does not write any files. Only
after reading the plan, in the test account:

    bash plugins.sh enable
    bash plugins.sh enable

The second enable should make no changes. The installer snapshots the old
layout privately, uses the installed defaults if no user shell.json exists,
and changes only the target bar entries. It does not re-add stock widgets
that the user intentionally removed. The separate source directory and scoped
layout changes do not replace existing DCC plugin files. If the layout
does not refresh automatically, use `omarchy restart shell` in the test
session after saving your work.

Test the Dungeon Gate, Dungeon System dashboard, ROOM buttons, HP/MP/LOOT,
clock/calendar, and the audio, Bluetooth, network, display, and power panels.
Check button, popup, and keyboard behavior and the session logs. The network
and device widgets contain the usual system controls; test potentially
disruptive operations only on disposable hardware or a VM. The live VM showed the bar, live HUD readings, and HP popup. Individual
hardware controls were not verified. At 664 pixels wide the bar overlapped;
it was readable at 1024 × 768.

    bash plugins.sh disable --dry-run
    bash plugins.sh disable

If the layout is still exactly as installed, disable restores the original
file byte-for-byte (or returns to packaged defaults). If unrelated settings
were edited, it reverses only unchanged managed widgets. If a managed widget
or managed source file was edited, it refuses to remove it. It does not reset
the rest of the desktop. See [the release checklist](docs/RELEASE.md).

## Release notes and publishing

See [verified results and limitations](RELEASE_NOTES.md) and the
[maintainer checklist](PUBLISHING.md).

## Wallpapers and licensing

Books 01–08 are a separate optional download, not bundled here. The core has
no wallpaper dependency. Do not release the art before confirming distribution
rights. No endorsement or affiliation is claimed. See NOTICE.md.

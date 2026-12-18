# DCC Omarchy v0.1.0-rc.1

First prerelease of this unofficial Dungeon Crawler Carl-inspired theme for
Omarchy. The core is an obsidian, amethyst, and royal-gold palette. The opt-in
Quickshell layout includes the Dungeon Gate, Dungeon System dashboard, ROOM
workspace buttons, HP/MP/LOOT meters, clock, and five system controls, plus
their shared QML support.

## Install

Preview the palette with `bash install.sh --dry-run`. Install it with
`bash install.sh`, then activate it manually with
`omarchy theme set dungeon-crawler-carl-omarchy`.
The palette alone does not change your widget layout.

To try the widgets, preview with `bash plugins.sh enable --dry-run`, then
enable with `bash plugins.sh enable` on a clean test setup. The installer
keeps a private layout backup and does not require root or edit system files.
Use `bash plugins.sh disable --dry-run` and `bash plugins.sh disable` to
remove the managed layout and plugin files. See the README before installing
on an already customized desktop.

## Verified on Omarchy 4.6.1-1

- Clean x86-64 QEMU test guest: all ten placements planned and enabled.
- Running enable a second time reported no changes.
- The HUD showed live readings, and clicking HP opened its details.
- Disable preview and disable succeeded; standalone palette activation loaded
  on the stock bar after rollback without the wallpaper pack.
- The bar was readable at 1024 × 768. At 664 pixels wide, the Dungeon System
  label overlapped its neighbors. Very narrow windows are a known limitation,
  not a supported layout claim.

## Not included or verified

- Wallpapers, illustrated launcher icons, custom menu patches, notification
  code patches, and system QML replacements are not in this release. This is
  not a backup or restore utility for a personal configuration.
- The guest test was offline. It did not validate real Wi-Fi, Bluetooth,
  power, or monitor hardware controls or other Omarchy versions.

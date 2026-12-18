# Release gates

- [x] Separate portable color configuration from personal archive and wallpapers.
- [x] Add non-root install, dry run, repeat install, and conservative uninstall.
- [x] Inventory the ten plugin entry points and `dcc-shared`; retain the
      upstream notice and record the shipped file hashes in plugin-sha256.txt.
      The redundant nested copy of the HUD metrics script is not bundled.
- [x] Make only scoped, reversible bar changes and keep the user's unrelated
      config. Exact rollback and rollback after unrelated edits pass in tests.
- [ ] Verify the current menu extensions, width changes, illustrated icons,
      and deeper notification styling separately. The test build contains the
      theme colors and Dungeon Gate button, not those native/system overrides.
      Do not bundle the old vendor-file patches without exact-version review.

- [x] Verify the 4.6.1-1 QEMU smoke test on a clean guest: ten placements,
      idempotent enable, live HUD with HP details, rollback, and standalone
      palette activation without wallpapers.
- [x] Record overlap at 664 pixels wide and readable layout at 1024 × 768.
- [x] Verify that the prerelease package retains the tested code and excludes
      personal configuration, VM images, and the separate artwork archive.
- [ ] Test all controls on real hardware and improve layout at narrow widths
      before calling the build stable.
- [ ] Resolve rights and dependencies before considering a separate artwork
      download. Do not add the optional wallpapers to this prerelease.
- [ ] The maintainer reviews the GitHub target commit, publishes the
      prerelease, and verifies the actual tagged clone link.

Upstream reference: [Omarchy 4.6.1 shell and plugin model](https://github.com/omacom/omarchy/blob/v4.6.1/docs/omarchy-shell.md).
Direct-QML layout reference: [Omarchy 4.6.1 BarModel.js](https://github.com/omacom/omarchy/blob/v4.6.1/shell/plugins/bar/BarModel.js).
Theme activation reference: [Omarchy 4.6.1 theme setter](https://github.com/omacom/omarchy/blob/v4.6.1/bin/omarchy-theme-set).

# Search Adaptive Kit — Changelog

## v0.12.1 — Search 1.0.31 compatibility

- Pin the official release tag v1.0.31 (`db6d8b7879d949c814ce8619a8ad3f1e125e97f2`, December 28, 2026).
- Preserve the new swipe-aware search field overlay; keep the adaptive chrome shade beneath it without breaking the native gesture.
- Use the adaptive active and hover row fills with Search's new sidebar Greys helpers, retaining the native fallback and glass policy.
- Retain the native-build type boundaries and the previous per-tab palette, updater and blank-tab fixes; extend the regression fixture.

## v0.12.0 — Search 1.0.30 compatibility

- Pin the official release tag v1.0.30 (`da77e7424f61bd56fe908bc0b00d6252b0d87868`, December 21, 2026), including upstream's signed-feed key changes.
- Preserve the new Arc sidebar environment and raised-tab geometry; use adaptive active, hover, and ink colours whenever the visible site has a palette.
- Adapt the new scaled Omnibox field and its preferences initialization; preserve native glass and transparency when no site palette is available.
- Split the long ContentView modifier chain at opaque SwiftUI view boundaries to avoid Xcode type-check timeouts, while retaining the original modifier order and window lifecycle.
- Extend patcher regression coverage for the changed anchors and retain the existing updater protections, blank-tab and floating-search policy.

## v0.11.2 — Search 1.0.29 release

- Pin the released Search 1.0.29 revision `20f73017c4725b8233db9461af57e953310da991` (December 13, 2026), not unreleased main. Includes upstream fixes for the bookmarks bar under horizontal tabs, sidebar address centering and settings row budget.
- Keep the existing adaptive chrome, blank-tab shade, search overlay and Swift settings compatibility logic unchanged. Gate promotion on the existing native macOS build and regressions.

## v0.11.1 — Blank tab chrome

- Do not dim the tab bar or sidebar when the actual blank tab's address field is visible. Floating search over existing pages still uses the adaptive search scrim. Native light/dark and Home appearance remain unchanged.
- Keep Search pinned to the tested 1.0.28 revision.

## v0.11 — Search 1.0.28 compatibility

- Pin Search `258ef5bfd05bcf4040fef0c6c258e0f8a5ee3333` (1.0.28, December 9, 2026).
- Tint both regular window/sidebar branches in HomeBlend, preserving upstream Home transitions and fallback glass behavior.
- Adapt both Omnibox and suggestions to PanelGround; keep the visible website palette while the search field is open and preserve native glass/ground when the palette is absent.
- Extend regression fixtures for the new anchor layout and preserve legacy compatibility. Native compilation and on-device UI validation are separate checks.

## v0.10 — Search 1.0.26 compatibility

- Pin Search `9c20e42a8be695ea2066c4e65230edb42d37f8f3` (1.0.26, December 6, 2026), including upstream's signed update-feed changes. Keep the mod's explicit rebuild/install flow and prevent stock binary replacement.
- Adapt the sidebar edge policy and compact tab fills to the new upstream, including `Greys.markLive`.
- Preserve the visible-tab palette policy from v0.9.2, adaptive plus button, search tint, Peek and rounded corners. Add targeted anchor and idempotence tests.

## v0.9.2 — Floating search palette regression

- Keep the currently visible website's own palette for the tab bar and floating search field (Cmd-T/Cmd-L/Cmd-K). Search creates a real new tab only on submission. Native and actual blank tabs still use neutral colors; never reuse another tab's report.
- Preserve the v0.9.1 adaptive plus button, native-page reset and detached WebKit message guard. Keep Search pinned to 1.0.24.
- Update Swift policy tests for dark and light pages, blank/native surfaces, and cancellation.

## v0.9.1 — Tab palette isolation and New Tab button

- Remove browser-wide last-website color caching. Blank tabs, native pages, and the floating New Tab composer use the neutral browser palette; dismissing the composer restores the active site's own report.
- Reset reports and invalidate pending snapshots when a tab becomes native or blank; ignore messages from detached WebKit views.
- Make the horizontal New Tab plus glyph and hover background use the same adaptive palette as the tab bar. Keep its original dimensions, hit area and animation.
- Keep Search pinned to the same 1.0.24 revision. Add Swift policy and patcher regression checks.

## v0.9 — December Search integration

- Adapt Tab navigation, App window and search field, sidebar, tab pills, omnibox placeholder and updater anchors to the December upstream redesign.
- Preserve native card clipping and use the existing TabBar corner cutouts at the page edge, below the optional toolbar and bookmarks rows.
- Retain the native Liquid Glass preference for uncolored pages; prefer the adaptive palette when a website color is detected.
- Pin Search `b93bec5f3b66fa0f78fe417e621ba9fda79e7e00` and reapply the patch in native CI to check idempotence.
- Native visual behavior needs verification on a Mac.


## v0.8.1 — Reproducible stable upstream builds

- Fix main builds after Search's December UI rewrite by pinning the compatible November 19 upstream commit `04194e9962209a0d3e503188f6288bb117d5faf3`.
- CI and the normal build script use the same immutable upstream SHA. The latest upstream remains an explicitly experimental option, not the default.
- Add a separate scheduled upstream patch-drift probe; it does not gate stable builds or change the pin.
- Keep upstream release notifications, but direct users to a compatible kit update instead of promising an immediate rebuild of the newest Search.
- This is a compatibility recovery, not a port to the December Liquid Glass rewrite. New upstream functionality and fixes are not included yet.

## v0.8 — Updated Search compatibility and GitHub diagnostics

- Work around an upstream Swift compile error in `Fold.swift` (`tabs` captured before its declaration) by explicitly reading `self.tabs`; no behavioral changes.

- Support the upstream November 2026 `Side.swift` background split while preserving drop-target highlight, SpaceWash, and high-contrast text.
- Support both the older Palette-based and current environment-Greys-based `TabPill`, retaining hue-aware text and pinned/hover fills.
- Improve GitHub branch/tag checks with a required User-Agent, explicit API version, meaningful HTTP/rate-limit errors, and graceful branch-only results when tags fail.
- Add regression tests for both generations of upstream source anchors, plus an upstream smoke check in CI. No changes to working Peek dimming or rounded page corners.


## v0.7 — Native settings & seamless page top corners

- Fixed Peek-mode dimming: the native horizontal tab strip, its icons and buttons now get the same 22% black overlay as Search's page scrim; vertical sidebar controls follow the same dimming.
- Hardened top-only rounded corners by clipping both the full SwiftUI page stage (including loading overlays) and its AppKit WebView host. The native corner mask refreshes on layout/window rehosting and respects flipped layer geometry.
- No artificial outline, border, gutter or added shadow is introduced.
- Rebuilt Appearance controls using Search's native `GroupBlock` → `Card` → `SettingRow` / `Rule` / `Switch` / `Pill` components instead of stock-blue SwiftUI toggles and free-floating buttons.
- Split color controls and GitHub mod updater into two correctly styled settings groups, preserving the existing explicit build/install confirmations.
- Removed the custom page-top outline, drawn border, and artificial 5-point gutter. Native AppKit clipping still rounds only the top corners when the horizontal tabbar is in use; same-color pages remain seamless.
- Added documentation of the macOS Apple Passwords helper allowlist and passkey entitlements that prevent unsigned/ad-hoc local builds from inheriting official Search's integration.
- Added regression tests to protect border-free rounding and Settings UI hooks.

## v0.6 — Settings and staged GitHub updates

- Fix light-page search field: light input is distinctly brighter than the dimmed page; dark inputs keep their hue.
- Dim the full horizontal toolbar including icons, tabs and buttons at the top-level window overlay, just under the omnibox.
- Expose five preferences in `search://settings/appearance`: adaptive colors, search overlay, rounded corners, diagnostics, and official release checks.
- Give top-only page corners a small gutter and faint edge, so the rounding is visible even when chrome and page match.
- Add opt-in GitHub update panel with branch/tag and exact SHA selection, two-step local build/staged install/restart, and a local build log. Nothing runs from GitHub without confirmation.
- Keep official Search release notifications enabled by default, blocking installation of unmodified official binaries over the patched app.
- Add mod update script and a managed checkout; never reset user-owned directories.
- Expand patch to `Settings.swift` and copy a second isolated module, `AdaptiveSettings.swift`.

## v0.5 — Shared palette, page geometry, safe official update notices

- Single per-window observer shared by tabs, toolbar and omnibox.
- Experimental top-only corner rounding of edge-to-edge WebViews.
- Check for official Search releases by default, without overwriting the modified browser.
- Optional CLI flags to disable release notifications.

## v0.4 — New-tab and modal tint

- Preserve the active site's last reliable background during new-tab creation.
- Detect RGB tint and alpha of modal overlays instead of assuming every backdrop is black.

## v0.3 — Search and smooth chrome

- 240 ms color transitions, search tint, hue-preserving HSL accent colors and bounded pixel snapshot fallback.

## v0.2 — Colors and stability

- Dominant top-edge color detector, hover/pinned tab palette, modal shading and stable tab strip.

## v0.1

- Initial adaptive chrome prototype.
### v0.7 — top corner compositor fix
- Browser page corner rounding is now enforced by two tiny corner cutouts rendered **above** WKWebView, filled with the toolbar's adaptive background. This avoids WebKit compositor layers bypassing ordinary SwiftUI and CALayer masks.
- The cutouts use no border, gutter or shadow; their fill follows Search and Peek overlay dimming. Existing Peek shading remains unchanged.
- Added idempotence and integration assertions for the cutout layer.

### v0.7 — corner placement correction
- Removed root-window corner overlay and its guessed `chrome.height` offset; cutouts are now attached directly to the page stage **before** SwiftUI padding and motion transforms.
- A visible pink cutout diagnostic is available only with `debug-on`, making wrong placement and an old app build easy to identify.
- Peek shading remains unchanged and is applied once above the page-attached cutouts.

### v0.7 — TabBar-hosted cutouts (verified install, diagnostics invisible)
- The installed SHA and all toggles were verified on the user's Mac; pink diagnostic corners were still absent, including on Search's internal Settings page.
- **Root cause:** the stage overlays were drawn under the separate TabBar and could be hidden by WKWebView/internal pages. The cutouts are now overlaid on **TabBar itself**, offset exactly 10 pt below its bottom edge. No border or page gap.
- In debug mode, pink corners plus a clear **ROUND DEBUG** marker must appear at the top edge of the page, providing an unambiguous geometry check. Peek implementation remains untouched.

### v0.7 — root cause: splitView flag always true
- Upstream Search `Preferences.splitView` defaults to `true` since its October 2026 Settings rework, even for a **single visible page**. Previous cutouts and stage clipping mistakenly required `!browser.prefs.splitView`, making them permanently disabled in the normal configuration. This explains why diagnostics showed no pink at all despite a verified installed SHA.
- Page top rounding now uses **`browser.activeSplit == nil`** (no actual multi-page split) instead of the feature flag. Preserve TabBar-hosted rendering and original Peek behavior.
- Added regression assertions to prevent this bug returning.

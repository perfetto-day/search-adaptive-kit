#!/usr/bin/env python3
"""Search Adaptive v0.12.1 overlay. Validates all anchors before touching files.

Works against a clean upstream checkout; safe to run twice on the same checkout.
The update script restores the kit's pinned upstream revision first so a new release is never
patched on top of a previous, possibly incompatible, patched source tree.
"""
from pathlib import Path
import argparse
import sys


def one(code: str, before: str, after: str, file: Path) -> str:
    n = code.count(before)
    if n != 1:
        raise RuntimeError(f"{file.name}: expected exactly one anchor, found {n}: {before[:100]!r}")
    return code.replace(before, after, 1)


def apply(repo: Path, kit: Path) -> None:
    root = repo / 'Sources' / 'Search'
    paths = {n: root / n for n in ['Tab.swift', 'App.swift', 'Side.swift', 'TabBar.swift', 'Omnibox.swift', 'Updater.swift', 'Stage.swift', 'Settings.swift', 'Fold.swift']}
    for file in paths.values():
        if not file.is_file():
            raise RuntimeError(f"Not a Search source tree: missing {file}")
    changes = {n: p.read_text(encoding='utf8') for n, p in paths.items()}
    design_path = root / 'Design.swift'
    if not design_path.is_file():
        raise RuntimeError(f"Not a Search source tree: missing {design_path}")
    design = design_path.read_text(encoding='utf8')
    modern_ui = '.modifier(CardClip(card: cardInsets,' in changes['App.swift']

    tab = paths['Tab.swift']; s = changes['Tab.swift']
    if 'private let adaptiveChromeRelay' not in s:
        s = one(s,
            '    @Published private(set) var cover: NSImage?',
            '''    @Published private(set) var cover: NSImage?

    // Search Adaptive v0.12.1. Only the active Tab's report is drawn in the chrome.
    @Published private(set) var adaptiveChromeReport = AdaptiveChromeReport()
    private let adaptiveChromeRelay = AdaptiveChromeRelay()
    private var adaptiveChromeGeneration = 0
    private var adaptiveChromeSnapshots = 0
    private var adaptiveChromeSnapshotKey: String?
    private var adaptiveChromeHasReport = false

    private func resetAdaptiveChromeForNativePage() {
        adaptiveChromeGeneration &+= 1
        adaptiveChromeSnapshots = 0
        adaptiveChromeSnapshotKey = nil
        adaptiveChromeHasReport = false
        if adaptiveChromeReport != AdaptiveChromeReport() {
            adaptiveChromeReport = AdaptiveChromeReport()
        }
    }

    func receiveAdaptiveChrome(_ body: [String: Any]) {
        guard isWeb, page == nil else { return }
        let proposed = (body["color"] as? String ?? "").lowercased()
        let dim = min(0.85, max(0, body["dim"] as? Double ?? 0))
        let shade = (body["shade"] as? String ?? "#000000").lowercased()
        let parsed = AdaptiveChrome.parse(proposed) == nil ? "" : proposed
        let color = parsed.isEmpty && dim > 0 ? adaptiveChromeReport.hex : parsed
        let next = AdaptiveChromeReport(hex: color, dim: dim,
                                        shade: AdaptiveChrome.parse(shade) == nil ? "#000000" : shade,
                                        source: body["source"] as? String ?? "dom",
                                        snapshot: body["snapshot"] as? Bool ?? false)
        adaptiveChromeHasReport = true
        if next != adaptiveChromeReport { adaptiveChromeReport = next }

        // Verify the actual painted top edge, not only its CSS. Sampling stays
        // bounded and is debounced after theme changes, so dark/light toggles
        // do not freeze the page or race a modal backdrop.
        guard next.snapshot, dim < 0.01,
              adaptiveChromeSnapshots < 4, let web = built,
              web.window != nil, web.bounds.width > 2, web.bounds.height > 2 else { return }
        let key = next.hex + "|" + next.source
        guard adaptiveChromeSnapshotKey != key else { return }
        adaptiveChromeSnapshotKey = key
        adaptiveChromeSnapshots += 1
        let generation = adaptiveChromeGeneration
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.16) { [weak self, weak web] in
            guard let self, let web, self.adaptiveChromeGeneration == generation,
                  self.adaptiveChromeReport.dim < 0.01,
                  self.adaptiveChromeReport.hex == next.hex else { return }
            let request = WKSnapshotConfiguration()
            request.rect = CGRect(x: 0, y: 0, width: web.bounds.width, height: min(3, web.bounds.height))
            request.afterScreenUpdates = true
            web.takeSnapshot(with: request) { [weak self] image, _ in
                MainActor.assumeIsolated {
                    guard let self, self.adaptiveChromeGeneration == generation,
                          self.adaptiveChromeReport.dim < 0.01,
                          self.adaptiveChromeReport.hex == next.hex,
                          let cg = image?.cgImage(forProposedRect: nil, context: nil, hints: nil),
                          let chosen = AdaptiveChrome.sample(cg) else { return }
                    self.adaptiveChromeReport = AdaptiveChromeReport(hex: chosen,
                        dim: 0, source: "pixels", snapshot: false)
                }
            }
        }
    }
''', tab)
        s = one(s,
            '    func didCommit() {',
            '''    func didCommit() {
        adaptiveChromeGeneration &+= 1
        adaptiveChromeSnapshots = 0
        adaptiveChromeSnapshotKey = nil
        adaptiveChromeHasReport = false
        let generation = adaptiveChromeGeneration
        // Carry the previous colour through navigation, rather than flashing
        // the window's default white during a dark-site page load.
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.2) { [weak self] in
            guard let self, self.adaptiveChromeGeneration == generation,
                  !self.adaptiveChromeHasReport else { return }
            self.adaptiveChromeReport = AdaptiveChromeReport()
        }''', tab)
        s = one(s,
            '        controller.add(dusk, contentWorld: Web.world, name: DuskRelay.name)',
            '''        controller.add(dusk, contentWorld: Web.world, name: DuskRelay.name)
        controller.removeScriptMessageHandler(forName: AdaptiveChromeRelay.name, contentWorld: .defaultClient)
        adaptiveChromeRelay.tab = self
        controller.add(adaptiveChromeRelay, contentWorld: .defaultClient, name: AdaptiveChromeRelay.name)''', tab)
        s = one(s,
            '        add(ScrollRelay.script, .atDocumentEnd, mainFrameOnly: true, in: Web.world)',
            '''        add(ScrollRelay.script, .atDocumentEnd, mainFrameOnly: true, in: Web.world)
        if AdaptiveChrome.enabled {
            add(AdaptiveChromeRelay.script, .atDocumentEnd, mainFrameOnly: true, in: .defaultClient)
        }''', tab)
        s = one(s,
            '        let controller = web.configuration.userContentController\n        Web.release(controller)\n        controller.removeAllUserScripts()',
            '''        let controller = web.configuration.userContentController
        controller.removeScriptMessageHandler(forName: AdaptiveChromeRelay.name, contentWorld: .defaultClient)
        Web.release(controller)
        controller.removeAllUserScripts()''', tab)
        # A tab can become an internal page or blank without changing its ID.
        # Clear its report and invalidate pending snapshots before it does.
        s = one(s,
            '    func show(_ next: InternalPage, stepping: Bool = true) {',
            '    func show(_ next: InternalPage, stepping: Bool = true) {\n        resetAdaptiveChromeForNativePage()', tab)
        s = one(s, '    func forget() {\n        address = nil',
            '    func forget() {\n        resetAdaptiveChromeForNativePage()\n        address = nil', tab)
        changes['Tab.swift'] = s

    app = paths['App.swift']; s = changes['App.swift']
    if 'AdaptiveChromeSurface(browser: browser' not in s:
        if modern_ui:
            # Search now has native glass and home-theme grounds. Preserve
            # those branches; only tint the normal page/window surface.
            # 1.0.28 blends the regular window ground with Home while
            # switching spaces. Tint both regular branches, not Home itself.
            if 'HomeBlend(mix: browser.washMix, atRest: browser.homeBehindChrome)' in s:
                s = one(s,
                    '\n                    cards ? Palette.frame : Palette.ground\n',
                    '\n                    AdaptiveChromeSurface(browser: browser, fallback: cards ? Palette.frame : Palette.ground)\n', app)
                s = one(s,
                    '\n                cards ? Palette.frame : Palette.ground\n',
                    '\n                AdaptiveChromeSurface(browser: browser, fallback: cards ? Palette.frame : Palette.ground)\n', app)
            else:
                s = one(s,
                    '                cards ? Palette.frame : Palette.ground',
                    '                AdaptiveChromeSurface(browser: browser, fallback: cards ? Palette.frame : Palette.ground)', app)
            s = one(s,
                '            Omnibox(browser: browser, over: true, high: browser.prefs.fieldOnWindow)',
                '''            Omnibox(browser: browser, over: true, high: browser.prefs.fieldOnWindow)
                .modifier(AdaptiveChromeSearchContext(browser: browser))''', app)
            s = one(s,
                '''                Omnibox(browser: browser, over: !(browser.active?.isBlank ?? true),
                        high: browser.prefs.newTabFieldHigh && (browser.active?.isBlank ?? true))''',
                '''                Omnibox(browser: browser, over: !(browser.active?.isBlank ?? true),
                        high: browser.prefs.newTabFieldHigh && (browser.active?.isBlank ?? true))
                    .modifier(AdaptiveChromeSearchContext(browser: browser))''', app)
        else:
            s = one(s,
                '(fullscreenTab != nil ? Color.black : cards ? Palette.frame : Palette.ground)',
                '''Group {
                    if fullscreenTab != nil { Color.black }
                    else { AdaptiveChromeSurface(browser: browser, fallback: cards ? Palette.frame : Palette.ground) }
                }''', app)
            s = one(s,
                '            Omnibox(browser: browser, over: !(browser.active?.isBlank ?? true))',
                """            Omnibox(browser: browser, over: !(browser.active?.isBlank ?? true))
                    .modifier(AdaptiveChromeSearchContext(browser: browser))""", app)
        # Window-level top strip shade is composited above tabs/buttons but
        # before the search field. A TabBar-only overlay missed native chrome.
        # Search 1.0.31 moves the field with the space swipe. Keep its
        # wrapper intact and composite our shade immediately underneath.
        field_overlay = '            .overlay { SwipeSided(side: browser.aheadDrawn) { _ in field } }'
        if field_overlay not in s:
            field_overlay = '            .overlay { field }'
        s = one(s, field_overlay,
            """            .overlay(alignment: .top) {
                if !browser.prefs.sidebar && fullscreenTab == nil {
                    AdaptiveChromeTopShade(browser: browser)
                        .frame(height: chrome.height)
                        .ignoresSafeArea()
                }
            }
""" + field_overlay, app)
        # Add a second clip around the *whole* stage, not just its WKWebView.
        # This also masks SwiftUI reader/cover overlays, without any border.
        if not modern_ui:
            s = one(s,
                '''            stage
                .modifier(CardEdge(on: cards && !browser.prefs.splitView))''',
                """            stage
                    .modifier(CardEdge(on: cards && !browser.prefs.splitView))
                    .clipShape(AdaptiveChromePageCorners(radius:
                        AdaptiveChrome.roundedTop && !cards && !browser.prefs.sidebar && browser.activeSplit == nil && fullscreenTab == nil
                        ? Metrics.cardRadius : 0))""", app)
        changes['App.swift'] = s
    # Search's TabBar is explicitly drawn *after* the stage in the window's
    # ZStack (and above AppKit's WKWebView compositor). Anchor corner cutouts
    # to the strip's bottom edge instead of the page, where even a correct
    # StageView mask may be obscured by WebKit or an internal Search page.
    if 'AdaptiveChromeTopCornerCutouts(browser: browser)' not in s:
        s = one(s,
            '''                TabBar(browser: browser)
                    .transition(.move(edge: .top).combined(with: .opacity))''',
            '''                TabBar(browser: browser)
                    .overlay(alignment: .bottom) {
                        if AdaptiveChrome.roundedTop && !cards && browser.activeSplit == nil {
                            AdaptiveChromeTopCornerCutouts(browser: browser)
                                .frame(height: Metrics.cardRadius)
                                .offset(y: Metrics.cardRadius)
                                .allowsHitTesting(false)
                        }
                    }
                    .transition(.move(edge: .top).combined(with: .opacity))''', app)
        if modern_ui:
            # The new toolbar/bookmarks rows can lie between tabs and the
            # page. Anchor to the actual edge below these rows.
            s = one(s, '                                .offset(y: Metrics.cardRadius)',
                '                                .offset(y: Metrics.cardRadius + toolbarHeight + (barShown ? BookmarksBar.height : 0))', app)
        changes['App.swift'] = s
    if not modern_ui and 'topCornersOnly: AdaptiveChrome.roundedTop' not in s:
        s = one(s,
            'Page(tab: tab, corner: cards ? Metrics.cardRadius : 0, browser: browser)',
            '''Page(tab: tab,
                 corner: cards || (AdaptiveChrome.roundedTop && !browser.prefs.sidebar && fullscreenTab == nil) ? Metrics.cardRadius : 0,
                 topCornersOnly: AdaptiveChrome.roundedTop && !cards && !browser.prefs.sidebar && fullscreenTab == nil,
                 browser: browser)''', app)
        changes['App.swift'] = s

    # Search 1.0.30's ContentView added more SwiftUI modifiers and
    # notifications; Xcode times out inferring the resulting giant generic
    # expression (reported at the final onAppear/watchKeys). Split at
    # existing boundaries using opaque View properties, without changing
    # modifier order, state ownership, identity, or event callbacks.
    if modern_ui and 'struct ContentView: View {' in s and '.onChange(of: browser.prefs.glassPages)' in s:
        if 'private var adaptiveWindowLayers: some View' not in s:
            s = one(s,
                '    var body: some View {\n        let _ = Bench.count("content")\n        window_',
                '    private var adaptiveWindowLayers: some View {\n        window_', app)
            s = one(s,
                '            .overlay { panels }',
                '            .overlay { panels }\n    }\n\n'
                '    private var adaptiveWindowChrome: some View {\n        adaptiveWindowLayers', app)
            s = one(s,
                '            .background(windowSetup)',
                '            .background(windowSetup)\n    }\n\n'
                '    private var adaptiveWindowAppearance: some View {\n        adaptiveWindowChrome', app)
            # Include the upstream explanation of the notification when
            # present, so it remains adjacent to the existing modifier.
            event = '            .onReceive(NotificationCenter.default.publisher(for: NSApplication.didResignActiveNotification))'
            comment = '            // Stepping away to another app:'
            if comment in s:
                event = comment
            s = one(s, event,
                '    }\n\n    private var adaptiveWindowEvents: some View {\n'
                '        adaptiveWindowAppearance\n' + event, app)
            event = '            .onReceive(NotificationCenter.default.publisher(for: NSWindow.willEnterFullScreenNotification))'
            s = one(s, event,
                '    }\n\n    private var adaptiveWindowScreenEvents: some View {\n'
                '        adaptiveWindowEvents\n' + event, app)
            event = '            .onChange(of: browser.fieldShowing) { _, showing in'
            s = one(s, event,
                '    }\n\n    var body: some View {\n        let _ = Bench.count("content")\n'
                '        adaptiveWindowScreenEvents\n' + event, app)
            changes['App.swift'] = s

    # Native AppKit rounding: SwiftUI-only clipping can leave WKWebView square.
    # Preserve the card's four-corner behavior and round only the top corners
    # of an edge-to-edge page beneath the horizontal tab bar.
    stage = paths['Stage.swift']; s = changes['Stage.swift']
    if not modern_ui and 'topCornersOnly: Bool' not in s:
        s = one(s,
            '    var corner: CGFloat = 0\n    /// The window, for a tab showing',
            '    var corner: CGFloat = 0\n    var topCornersOnly: Bool = false\n    /// The window, for a tab showing', stage)
        s = one(s,
            'WebStage(page: !tab.isWeb || tab.asleep || tab.floating ? nil : tab.web, corner: corner)',
            'WebStage(page: !tab.isWeb || tab.asleep || tab.floating ? nil : tab.web, corner: corner, topCornersOnly: topCornersOnly)', stage)
        s = one(s,
            'struct WebStage: NSViewRepresentable {\n    let page: NSView?\n    var corner: CGFloat = 0',
            'struct WebStage: NSViewRepresentable {\n    let page: NSView?\n    var corner: CGFloat = 0\n    var topCornersOnly: Bool = false', stage)
        s = one(s,
            '        view.corner = corner\n        view.show(page)',
            '        view.topCornersOnly = topCornersOnly\n        view.corner = corner\n        view.show(page)', stage)
        s = one(s,
            '''    var corner: CGFloat = 0 {
        didSet {
            guard corner != oldValue else { return }
            wantsLayer = true
            layer?.cornerRadius = corner
            layer?.cornerCurve = .continuous
            layer?.masksToBounds = corner > 0
        }
    }''',
            '''    var corner: CGFloat = 0 {
        didSet { if corner != oldValue { updateCornerMask() } }
    }
    var topCornersOnly = false {
        didSet { if topCornersOnly != oldValue { updateCornerMask() } }
    }

    private func updateCornerMask() {
        wantsLayer = true
        layer?.cornerRadius = corner
        layer?.cornerCurve = .continuous
        // Account for layers whose Y axis is inverted by AppKit hosting.
        // Never select the bottom two corners for the top-only page style.
        if topCornersOnly {
            layer?.maskedCorners = layer?.isGeometryFlipped == true
                ? [.layerMinXMinYCorner, .layerMaxXMinYCorner]
                : [.layerMinXMaxYCorner, .layerMaxXMaxYCorner]
        } else {
            layer?.maskedCorners = [.layerMinXMinYCorner, .layerMaxXMinYCorner,
                                    .layerMinXMaxYCorner, .layerMaxXMaxYCorner]
        }
        layer?.masksToBounds = corner > 0
    }

    override func viewDidMoveToWindow() {
        super.viewDidMoveToWindow()
        if corner > 0 { updateCornerMask() }
    }''', stage)
        s = one(s,
            '''    override func layout() {
        super.layout()
        settle()
    }''',
            '''    override func layout() {
        super.layout()
        if corner > 0 { updateCornerMask() }
        settle()
    }''', stage)
        changes['Stage.swift'] = s

    side = paths['Side.swift']; s = changes['Side.swift']
    if 'AdaptiveChromeStyle(browser: browser, greys: greys)' not in s:
        # Search 1.0.30 inserts the Arc sidebar environment between Greys
        # and the width modifier. Preserve it and let the adaptive modifier
        # provide Greys as before.
        arc_env = '        .environment(\\.arcSidebar, arc)\n'
        sidebar_style = '        .environment(\\.greys, greys)\n'
        width = '        .frame(width: width)'
        if sidebar_style + arc_env + width in s:
            s = one(s, sidebar_style + arc_env + width,
                '        .modifier(AdaptiveChromeStyle(browser: browser, greys: greys))\n' + arc_env + width, side)
        else:
            s = one(s, sidebar_style + width,
                '        .modifier(AdaptiveChromeStyle(browser: browser, greys: greys))\n' + width, side)
        # Search 2026-11 split the resting background and drop hover into
        # distinct ZStack layers. Preserve their order (especially SpaceWash).
        old_ground = '                landing ? greys.hover : onFrame ? Palette.frame : Palette.ground'
        split_ground = '''                onFrame ? Palette.frame : Palette.ground
                if landing { greys.hover }'''
        if old_ground in s:
            s = one(s, old_ground,
                '''                if landing { greys.hover }
                else { AdaptiveChromeSurface(browser: browser, fallback: onFrame ? Palette.frame : Palette.ground) }''', side)
        elif split_ground in s:
            s = one(s, split_ground,
                '''                AdaptiveChromeSurface(browser: browser, fallback: onFrame ? Palette.frame : Palette.ground)
                if landing { greys.hover }''', side)
        elif modern_ui:
            s = one(s,
                '                    onFrame ? Palette.frame : Palette.ground',
                '                    AdaptiveChromeSurface(browser: browser, fallback: onFrame ? Palette.frame : Palette.ground)', side)
        else:
            raise RuntimeError('Side.swift: unknown sidebar ground / landing structure')
        if modern_ui and 'HomeBlend(mix: browser.washMix, atRest: overHome)' in s:
            s = one(s,
                'if browser.columnGround { onFrame ? Palette.frame : Palette.ground }',
                'if browser.columnGround { AdaptiveChromeSurface(browser: browser, fallback: onFrame ? Palette.frame : Palette.ground) }', side)
        if modern_ui:
            # Search 1.0.26 centralizes the edge policy to account for glass.
            # Keep its own predicate intact; only suppress the hairline in
            # adaptive mode, just as on the previous inline predicate.
            edge_line = '''            if Self.edgeLine(onFrame: onFrame, onGlass: browser.glassUnder,
                             homeBehind: browser.homeBehindChrome, folded: browser.folded) {'''
            if edge_line in s:
                s = one(s, edge_line,
                    '''            if Self.edgeLine(onFrame: onFrame, onGlass: browser.glassUnder,
                             homeBehind: browser.homeBehindChrome, folded: browser.folded) && !AdaptiveChrome.enabled {''', side)
            else:
                s = one(s,
                    '            if !onFrame || (browser.homeBehindChrome && !browser.folded) {',
                    '            if (!onFrame || (browser.homeBehindChrome && !browser.folded)) && !AdaptiveChrome.enabled {', side)
        else:
            s = one(s,
                'if !onFrame { Rectangle().fill(Palette.hairline).frame(width: 1) }',
                'if !onFrame && !AdaptiveChrome.enabled { Rectangle().fill(Palette.hairline).frame(width: 1) }', side)
        # The row's ink should follow the same palette as its greys (not Search's neutral ink).
        anchor = 'private struct SideRow: View, Equatable {'
        s = one(s, anchor,
            anchor + '\n    @Environment(\\.adaptiveChromePalette) private var adaptive', side)
        old_row = '''    private var colour: Color {
        if live { return Palette.ink }
        let colour = hovering ? Palette.ink.opacity(0.7) : Palette.muted
        return putAway ? colour.opacity(0.45) : colour
    }'''
        current_row = '''    private var colour: Color {
        if live || prefs.highContrastText {
            return putAway ? Palette.ink.opacity(0.45) : Palette.ink
        }
        let colour = hovering ? Palette.ink.opacity(0.7) : greys.muted
        return putAway ? colour.opacity(0.45) : colour
    }'''
        if old_row in s:
            s = one(s, old_row,
                '''    private var colour: Color {
        if live { return adaptive?.ink ?? Palette.ink }
        let colour = hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.7) : (adaptive?.muted ?? Palette.muted)
        return putAway ? colour.opacity(0.45) : colour
    }''', side)
        elif current_row in s:
            s = one(s, current_row,
                '''    private var colour: Color {
        let ink = adaptive?.ink ?? Palette.ink
        if live || prefs.highContrastText {
            return putAway ? ink.opacity(0.45) : ink
        }
        let colour = hovering ? ink.opacity(0.7) : (adaptive?.muted ?? greys.muted)
        return putAway ? colour.opacity(0.45) : colour
    }''', side)
        elif 'if isArc {\n            return hovering ? Palette.ink.opacity(0.92)' in s:
            s = one(s,
                '''    private var ink: Color {
        if live || prefs.highContrastText { return Palette.ink }
        if isArc {
            return hovering ? Palette.ink.opacity(0.92) : Palette.ink.opacity(0.76)
        }
        return hovering ? Palette.ink.opacity(0.7) : greys.muted
    }''',
                '''    private var ink: Color {
        let ink = adaptive?.ink ?? Palette.ink
        if live || prefs.highContrastText { return ink }
        if isArc {
            return hovering ? ink.opacity(0.92) : ink.opacity(0.76)
        }
        return hovering ? ink.opacity(0.7) : (adaptive?.muted ?? greys.muted)
    }''', side)
            # Keep the optional Arc raised-card geometry and native colours
            # when no site palette exists; never paint a white active card
            # over an adaptive dark or coloured sidebar.
            # 1.0.31 moves both native row colours into Greys helpers.
            live_fill = 'greys.sidebarRowLive(arc: isArc, dark: scheme == .dark)'
            hover_fill = 'greys.sidebarRowHover(arc: isArc, dark: scheme == .dark)'
            if live_fill in s:
                s = one(s, live_fill, '(adaptive?.active ?? ' + live_fill + ')', side)
                s = one(s, hover_fill, 'adaptive?.hover ?? ' + hover_fill, side)
            else:
                s = one(s,
                    'isArc ? (scheme == .dark ? Color.white.opacity(0.16) : Color.white.opacity(0.92))',
                    'isArc ? (adaptive?.active ?? (scheme == .dark ? Color.white.opacity(0.16) : Color.white.opacity(0.92)))', side)
                s = one(s,
                    'isArc ? (scheme == .dark ? Color.white.opacity(0.07) : Color.black.opacity(0.045))',
                    'isArc ? (adaptive?.hover ?? (scheme == .dark ? Color.white.opacity(0.07) : Color.black.opacity(0.045)))', side)
        elif modern_ui:
            s = one(s,
                '''    private var ink: Color {
        if live || prefs.highContrastText { return Palette.ink }
        return hovering ? Palette.ink.opacity(0.7) : greys.muted
    }''',
                '''    private var ink: Color {
        let ink = adaptive?.ink ?? Palette.ink
        if live || prefs.highContrastText { return ink }
        return hovering ? ink.opacity(0.7) : (adaptive?.muted ?? greys.muted)
    }''', side)
        else:
            raise RuntimeError('Side.swift: unknown SideRow colour structure')
        # Shared toolbar Door (back/forward/reload, bookmarks) also needs
        # proper contrast. It appears in both the horizontal and side layouts.
        s = one(s,
            'struct Door: View {\n    @Environment(\\.greys) private var greys',
            'struct Door: View {\n    @Environment(\\.adaptiveChromePalette) private var adaptive\n    @Environment(\\.greys) private var greys', side)
        door_muted = 'greys.muted' if modern_ui else 'Palette.muted'
        s = one(s,
            f'                .foregroundStyle(on ? Palette.ink : (hovering ? Palette.ink.opacity(0.7) : {door_muted}))',
            f'                .foregroundStyle(on ? (adaptive?.ink ?? Palette.ink) : (hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.7) : (adaptive?.muted ?? {door_muted})))', side)
        # Sidebar action buttons share the tint too.
        s = one(s,
            'struct Quiet: View {\n    @Environment(\\.greys) private var greys',
            'struct Quiet: View {\n    @Environment(\\.adaptiveChromePalette) private var adaptive\n    @Environment(\\.greys) private var greys', side)
        # Newer Search derives its faint ink from the current Greys scheme.
        old_quiet = '            .foregroundStyle(hovering ? Palette.ink.opacity(0.7) : Palette.faint)'
        current_quiet = '            .foregroundStyle(hovering ? Palette.ink.opacity(0.7) : greys.faint)'
        if old_quiet in s:
            s = one(s, old_quiet,
                '            .foregroundStyle(hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.7) : (adaptive?.muted ?? Palette.faint))', side)
        elif current_quiet in s:
            s = one(s, current_quiet,
                '            .foregroundStyle(hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.7) : (adaptive?.muted ?? greys.faint))', side)
        elif '            .foregroundStyle(arc ? (hovering ? Palette.ink.opacity(0.92)' in s:
            s = one(s,
                '''            .foregroundStyle(arc ? (hovering ? Palette.ink.opacity(0.92) : Palette.ink.opacity(0.68))
                             : (hovering ? Palette.ink.opacity(0.7) : greys.faint))''',
                '''            .foregroundStyle(arc ? (hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.92) : (adaptive?.ink ?? Palette.ink).opacity(0.68))
                             : (hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.7) : (adaptive?.muted ?? greys.faint)))''', side)
        else:
            raise RuntimeError('Side.swift: unknown Quiet text colour structure')
        changes['Side.swift'] = s

    bar = paths['TabBar.swift']; s = changes['TabBar.swift']
    if 'AdaptiveChromeStyle(browser: browser, greys: .white' not in s:
        s = one(s,
            '''        .animation(Motion.settle, value: browser.tabs.map(\\.id))
    }

    // MARK: - the spaces, one above the other''',
            '''        // Avoid animating the entire toolbar when adding/closing a tab.
        // Individual tab pills retain their own animations.
        .animation(nil, value: browser.tabs.map(\\.id))
        .background(AdaptiveChromeSurface(browser: browser, fallback: Palette.ground))
        .modifier(AdaptiveChromeStyle(browser: browser, greys: .white, diagnostic: true, shadeSearch: false))
    }

    // MARK: - the spaces, one above the other''', bar)
        s = one(s,
            '''private struct TabPill: View, Equatable {
    @Environment(\\.tabShortcutNumbers) private var shortcutNumbers''',
            '''private struct TabPill: View, Equatable {
    @Environment(\\.adaptiveChromePalette) private var adaptive
    @Environment(\\.tabShortcutNumbers) private var shortcutNumbers''', bar)
        # Limit replacements to TabPill itself rather than changing the rest of Search.
        start = s.index('private struct TabPill: View, Equatable {')
        end = s.index('/// The address, inside its own tab.', start)
        pill = s[start:end]
        if ('Rectangle().fill(pinned ? greys.pinLive : greys.wash)' in pill or
                'Rectangle().fill(pinned ? greys.pinLive : (liquid ? Color.clear : greys.wash))' in pill or
                'Rectangle().fill(pinned ? greys.pinLive : (liquid ? Color.clear : compact ? greys.markLive : greys.wash))' in pill):
            # Current Search uses @Environment(\.greys) for pill backgrounds.
            # AdaptiveChromeStyle already provides a tinted Greys instance;
            # don't replace these fills with different colors or break reading
            # progress / high contrast settings.
            pill = one(pill,
                '''    private var colour: Color {
        if live || prefs.highContrastText { return Palette.ink }
        return hovering ? Palette.ink.opacity(0.7) : greys.muted
    }''',
                '''    private var colour: Color {
        let ink = adaptive?.ink ?? Palette.ink
        if live || prefs.highContrastText { return ink }
        return hovering ? ink.opacity(0.7) : (adaptive?.muted ?? greys.muted)
    }''', bar)
            pill = one(pill,
                '.strokeBorder(Palette.ink.opacity(0.35), lineWidth: 1)',
                '.strokeBorder((adaptive?.ink ?? Palette.ink).opacity(0.35), lineWidth: 1)', bar)
        elif 'Rectangle().fill(pinned ? Palette.pinLive : Palette.wash)' in pill:
            expected = {
                'Rectangle().fill(pinned ? Palette.pinLive : Palette.wash)': 'Rectangle().fill(pinned ? (adaptive?.pin ?? Palette.pinLive) : (adaptive?.active ?? Palette.wash))',
                '.fill(Palette.wash)': '.fill(adaptive?.active ?? Palette.wash)',
                '.fill(Palette.hover)': '.fill(adaptive?.hover ?? Palette.hover)',
                '.fill(Palette.wash.opacity(0.55))': '.fill(adaptive?.tile ?? Palette.wash.opacity(0.55))',
                '''    private var colour: Color {
        if live { return Palette.ink }
        return hovering ? Palette.ink.opacity(0.7) : Palette.muted
    }''': '''    private var colour: Color {
        if live { return adaptive?.ink ?? Palette.ink }
        return hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.7) : (adaptive?.muted ?? Palette.muted)
    }'''
            }
            for before, after in expected.items():
                pill = one(pill, before, after, bar)
        else:
            raise RuntimeError('TabBar.swift: unknown TabPill ground structure')
        s = s[:start] + pill + s[end:]
        # Keep the upstream button action, sizing, hover animation and
        # accessibility. Only move its label into a palette-aware child.
        s = one(s,
            '''                        Image(systemName: "plus")
                            .font(.system(size: 10, weight: .medium))
                            .foregroundStyle(Palette.muted)
                            .frame(width: 15, height: 15)
                            .padding(.horizontal, 7)
                            .padding(.vertical, 6)
                            .contentShape(RoundedRectangle(cornerRadius: 9, style: .continuous))
                            .background(
                                RoundedRectangle(cornerRadius: 9, style: .continuous)
                                    .fill(plussed ? Palette.hover : .clear)
                            )''',
            '                        AdaptiveChromeNewTabLabel(hovering: plussed)', bar)
        changes['TabBar.swift'] = s

    # Search's native URL panel has its own hard-coded neutral palette and a
    # site-independent white scrim. The search context keeps AppKit text, the
    # SwiftUI field, and the page/topbar shade consistent with the site.
    omnibox = paths['Omnibox.swift']; s = changes['Omnibox.swift']
    if 'private var actualAdaptive: AdaptiveChromePalette?' not in s:
        s = one(s, 'struct Omnibox: View {',
            '''@MainActor
struct Omnibox: View {
    @Environment(\\.adaptiveChromePalette) private var adaptive
    @Environment(\\.colorScheme) private var inheritedScheme
    @ObservedObject private var adaptiveLive: AdaptiveChromeLive
    private var actualAdaptive: AdaptiveChromePalette? { adaptiveLive.palette }
    private var adaptiveSearchScrim: Color? {
        guard AdaptiveChrome.enabled, AdaptiveChrome.searchTint else { return nil }
        return actualAdaptive?.searchScrim ?? AdaptiveChrome.neutralSearchScrim(inheritedScheme)
    }''', omnibox)
        typing_init = '        self.typing = browser.typing\n'
        prefs_init = '        self.prefs = browser.prefs\n'
        over_init = '        self.over = over'
        if typing_init + prefs_init + over_init in s:
            s = one(s, typing_init + prefs_init + over_init,
                typing_init + prefs_init +
                '        _adaptiveLive = ObservedObject(wrappedValue: AdaptiveChromeLive.shared(for: browser))\n' + over_init, omnibox)
        else:
            s = one(s, typing_init + over_init,
                typing_init +
                '        _adaptiveLive = ObservedObject(wrappedValue: AdaptiveChromeLive.shared(for: browser))\n' + over_init, omnibox)
        s = one(s,
            '        .allowsHitTesting(browser.fieldShowing)',
            '''        .allowsHitTesting(browser.fieldShowing)
        .environment(\\.adaptiveChromePalette, actualAdaptive)
        .environment(\\.colorScheme, actualAdaptive.map { $0.dark ? ColorScheme.dark : .light } ?? inheritedScheme)''', omnibox)
        if modern_ui:
            s = one(s,
                '                        .fill(Palette.ground.opacity(browser.prefs.fieldHidesPage ? 1 : 0.74))',
                '                        .fill(browser.prefs.fieldHidesPage ? (actualAdaptive?.background ?? Palette.ground) : (adaptiveSearchScrim ?? Palette.ground.opacity(0.74)))', omnibox)
        else:
            s = one(s,
                '                        .fill(Palette.ground.opacity(0.74))',
                '                        .fill(adaptiveSearchScrim ?? Palette.ground.opacity(0.74))', omnibox)
        # 1.0.28 gives the field and list a native glass-aware PanelGround.
        # Retain it when adaptive colors are unavailable; otherwise both
        # surfaces must use the visible site's palette (not glass or white).
        panel = 'PanelGround(glassy: browser.glassy, style: browser.prefs.glassStyle, cornerRadius: 14)'
        scaled_panel = panel.replace('cornerRadius: 14)', 'cornerRadius: 14 * scale)')
        scaled_ground = '                    ' + scaled_panel + '\n                        .opacity(1 - clarity * 0.7)'
        if scaled_ground in s:
            s = one(s, scaled_ground,
                '''                    if let palette = actualAdaptive {
                        RoundedRectangle(cornerRadius: 14 * scale, style: .continuous).fill(palette.searchField)
                    } else {
                        ''' + scaled_panel + '''
                            .opacity(1 - clarity * 0.7)
                    }''', omnibox)
        elif panel in s:
            s = one(s,
                '                    ' + panel,
                '''                    if let palette = actualAdaptive {
                        RoundedRectangle(cornerRadius: 14, style: .continuous).fill(palette.searchField)
                    } else {
                        ''' + panel + '''
                    }''', omnibox)
        else:
            s = one(s,
                '                        .fill(Palette.ground)',
                '                        .fill(actualAdaptive?.searchField ?? Palette.ground)', omnibox)
        s = one(s,
            '                        refused ? Color.red.opacity(0.35) : Palette.hairline,',
            '                        refused ? Color.red.opacity(0.35) : (actualAdaptive?.hairline ?? Palette.hairline),', omnibox)
        if '        .background { ' + panel + ' }' in s:
            s = one(s,
                '        .background { ' + panel + ' }',
                '''        .background {
            if let palette = actualAdaptive {
                RoundedRectangle(cornerRadius: 14, style: .continuous).fill(palette.searchField)
            } else {
                ''' + panel + '''
            }
        }''', omnibox)
        else:
            s = one(s,
                '        .background(Palette.ground, in: RoundedRectangle(cornerRadius: 14, style: .continuous))',
                '        .background(actualAdaptive?.searchField ?? Palette.ground, in: RoundedRectangle(cornerRadius: 14, style: .continuous))', omnibox)
        s = one(s,
            'struct AddressField: NSViewRepresentable {',
            'struct AddressField: NSViewRepresentable {\n    @Environment(\\.adaptiveChromePalette) private var adaptive', omnibox)
        s = one(s, '        field.textColor = Palette.NS.ink',
            '        field.textColor = adaptive?.inkNS ?? Palette.NS.ink', omnibox)
        placeholder_args = 'words, size: size' if modern_ui else 'words'
        placeholder_decl = '_ words: String, size: CGFloat' if modern_ui else '_ words: String'
        s = one(s, f'    private static func placeholder({placeholder_decl}) -> NSAttributedString {{',
            f'    private static func placeholder({placeholder_decl}, ink: NSColor? = nil) -> NSAttributedString {{', omnibox)
        s = one(s, '                .foregroundColor: NSColor(Palette.ink.opacity(0.3)),',
            '                .foregroundColor: ink?.withAlphaComponent(0.42) ?? NSColor(Palette.ink.opacity(0.3)),', omnibox)
        if s.count(f'Self.placeholder({placeholder_args})') != 2:
            raise RuntimeError('Omnibox.swift: expected two placeholder call sites')
        s = s.replace(f'Self.placeholder({placeholder_args})', f'Self.placeholder({placeholder_args}, ink: adaptive?.inkNS)')
        s = one(s, '        let coordinator = context.coordinator\n        coordinator.browser = browser',
            '        let coordinator = context.coordinator\n        field.textColor = adaptive?.inkNS ?? Palette.NS.ink\n        coordinator.browser = browser', omnibox)
        # Search suggestions and site chip also need readable hue-aware ink.
        # Only the compact Omnibox views are touched, not Search's global design.
        for component in ['    struct Row: View {', 'private struct SiteIcon: View {',
                          'private struct SiteChip: View {', 'private struct SiteOfferRow: View {']:
            s = one(s, component,
                component + '\n    @Environment(\\.adaptiveChromePalette) private var adaptive', omnibox)
        front, divider, tail = s.partition('/// The breath under the field:')
        if not divider:
            raise RuntimeError('Omnibox.swift: missing breath section')
        front = front.replace('.foregroundStyle(Palette.ink)', '.foregroundStyle(adaptive?.ink ?? Palette.ink)')
        front = front.replace('.foregroundStyle(Palette.muted)', '.foregroundStyle(adaptive?.muted ?? Palette.muted)')
        front = front.replace('.fill(Palette.wash)', '.fill(adaptive?.active ?? Palette.wash)')
        front = front.replace('.fill(Palette.hover)', '.fill(adaptive?.hover ?? Palette.hover)')
        front = front.replace('.background(Palette.wash,', '.background(adaptive?.active ?? Palette.wash,')
        front = front.replace('.strokeBorder(Palette.hairline,', '.strokeBorder(adaptive?.hairline ?? Palette.hairline,')
        s = front + divider + tail
        changes['Omnibox.swift'] = s

    settings = paths['Settings.swift']; s = changes['Settings.swift']
    if 'AdaptiveSettingsPanel(browser: browser)' not in s:
        s = one(s,
            '''        case .keyboard:
            groups(of: page)''',
            '''        case .appearance:
            groups(of: page)
            GroupBlock(title: "Search Adaptive", icon: "paintbrush.pointed") {
                Card { AdaptiveSettingsPanel(browser: browser) }
            }
            GroupBlock(title: "Mod updates", icon: "arrow.triangle.2.circlepath") {
                Card { AdaptiveUpdateSettingsPanel() }
            }
        case .keyboard:
            groups(of: page)''', settings)
        changes['Settings.swift'] = s

    # Xcode's newer Swift compiler can infer SettingsPanel.Body in terms
    # of itself (OpaqueTypeInference), as reported with Search 1.0.28.
    # Give only this root view a concrete type boundary. Keep all existing
    # modifiers, navigation, identity, and native settings rows intact.
    if 'HomeBlend(mix: browser.washMix, atRest: browser.homeBehindChrome)' in changes['App.swift']:
        s = changes['Settings.swift']
        if '    var body: AnyView {\n        AnyView(Group {' not in s:
            s = one(s,
                '''    var body: some View {
        Group {
            if asTab { tabbed } else { card }''',
                '''    var body: AnyView {
        AnyView(Group {
            if asTab { tabbed } else { card }''', settings)
            s = one(s,
                '''        .onChange(of: page) { _, page in if page == .whatsNew { sawNews() } }
    }''',
                '''        .onChange(of: page) { _, page in if page == .whatsNew { sawNews() } })
    }''', settings)
            changes['Settings.swift'] = s
        # The root AnyView alone does not stop the compiler expanding
        # every category's generic control type into every settings row.
        # Erase each category at the dispatch boundary and the auxiliary
        # row content separately; retain all native control implementations.
        s = changes['Settings.swift']
        if 'private func pageControl(_ item: SettingsItem) -> AnyView' not in s:
            s = one(s,
                '''    @ViewBuilder
    private func pageControl(_ item: SettingsItem) -> some View {
        switch item.page {
        case .general: generalControl(item.id)
        case .appearance: appearanceControl(item.id)
        case .themes: ThemesPage(prefs: prefs)
        case .tabs: tabsControl(item.id)
        case .browsing: browsingControl(item.id)
        case .spaces: spacesControl(item.id)
        case .passwords, .privacy: keptControl(item.id)
        case .keyboard, .about: otherControl(item.id)
        default: EmptyView()
        }
    }''',
                '''    private func pageControl(_ item: SettingsItem) -> AnyView {
        switch item.page {
        case .general: return AnyView(generalControl(item.id))
        case .appearance: return AnyView(appearanceControl(item.id))
        case .themes: return AnyView(ThemesPage(prefs: prefs))
        case .tabs: return AnyView(tabsControl(item.id))
        case .browsing: return AnyView(browsingControl(item.id))
        case .spaces: return AnyView(spacesControl(item.id))
        case .passwords, .privacy: return AnyView(keptControl(item.id))
        case .keyboard, .about: return AnyView(otherControl(item.id))
        default: return AnyView(EmptyView())
        }
    }''', settings)
            s = one(s,
                '''    @ViewBuilder
    private func after(_ item: SettingsItem, searched: Bool) -> some View {''',
                '''    private func after(_ item: SettingsItem, searched: Bool) -> AnyView {
        AnyView(adaptiveAfterContent(item, searched: searched))
    }

    @ViewBuilder
    private func adaptiveAfterContent(_ item: SettingsItem, searched: Bool) -> some View {''', settings)
            changes['Settings.swift'] = s

    # Keep upstream release checks on by default; block binary replacement.
    updater = paths['Updater.swift']; s = changes['Updater.swift']
    if 'AdaptiveChrome.updateChecksEnabled' not in s:
        s = one(s,
            '        self.say = say\n        Swap.sweep()',
            '        self.say = say\n        if AdaptiveChrome.installed && !AdaptiveChrome.updateChecksEnabled { return }\n        Swap.sweep()', updater)
        s = one(s,
            '    private func checkIfDue() {',
            '    private func checkIfDue() {\n        if AdaptiveChrome.installed && !AdaptiveChrome.updateChecksEnabled { return }', updater)
        s = one(s,
            '            done(found)',
            '''            done(found)
            if AdaptiveChrome.installed {
                if case .waiting(let known) = stage, known == found { return }
                stage = .waiting(found)
                say?("Search \\(found.version) is available — check for a compatible Search Adaptive update")
                return
            }''', updater)
        s = one(s,
            '    func checkByHand() {',
            '''    func checkByHand() {
        if AdaptiveChrome.installed, case .waiting(let known) = stage {
            say?("Search \\(known.version) is available — check for a compatible Search Adaptive update")
            return
        }''', updater)
        s = one(s,
            '    func install() {',
            '''    func install() {
        if AdaptiveChrome.installed {
            say?("Check for a compatible Search Adaptive update, then rebuild Search Adaptive")
            return
        }''', updater)
        s = one(s,
            '    private func take(_ release: Release) {',
            '    private func take(_ release: Release) {\n        if AdaptiveChrome.installed { return }', updater)
        changes['Updater.swift'] = s

    # Upstream Search 1323fdc (and later) uses a local 'tabs' inside its own
    # initialization closure. Swift rejects this as capture-before-declaration.
    # Refer explicitly to Browser.tabs to preserve the intended lookup.
    fold = paths['Fold.swift']
    s = changes['Fold.swift']
    shadowed_tabs = 'let tabs = activeSplit.map { pair in pair.tabs.compactMap { id in tabs.first { $0.id == id } } } ?? [active]'
    explicit_tabs = 'let tabs = activeSplit.map { pair in pair.tabs.compactMap { id in self.tabs.first { $0.id == id } } } ?? [active]'
    if shadowed_tabs in s:
        s = one(s, shadowed_tabs, explicit_tabs, fold)
        changes['Fold.swift'] = s
    # An upstream fix using 'self.tabs' already needs no modification.

    modules = ['AdaptiveChrome.swift', 'AdaptiveSettings.swift']
    for module in modules:
        if not (kit / module).is_file():
            raise RuntimeError(f"Missing {kit / module}")
    module_sources = {n: (kit / n).read_text(encoding='utf8') for n in modules}

    # Search changed Greys from a four-color palette to eight colors in
    # November 2026. Adapt the *copied module*, not Search's Design.swift.
    # This keeps the patch compatible with older and newer upstream commits.
    if ('let washOnTile: Color' in design and
            'let hoverOnTile: Color' in design and
            'let muted: Color' in design and 'let faint: Color' in design):
        module_sources['AdaptiveChrome.swift'] = one(
            module_sources['AdaptiveChrome.swift'],
            '    var greys: Greys { Greys(wash: active, hover: hover, tile: tile, pinLive: pin) }',
            '''    var greys: Greys {
        Greys(wash: active, hover: hover, tile: tile, pinLive: pin,
              washOnTile: active, hoverOnTile: hover, muted: muted,
              faint: muted.opacity(0.62))
    }''', design_path)
        # 1.0.26 adds a separate live fill for compact, mark-only tabs.
        # Match upstream's light/dark policy without flattening its geometry.
        if 'let markLive: Color' in design:
            module_sources['AdaptiveChrome.swift'] = one(
                module_sources['AdaptiveChrome.swift'],
                'Greys(wash: active, hover: hover, tile: tile, pinLive: pin,\n',
                'Greys(wash: active, hover: hover, tile: tile, pinLive: pin, markLive: dark ? pin : active,\n',
                design_path)
    elif 'struct Greys' in design and 'let wash: Color' in design and 'let pinLive: Color' in design:
        # Original four-color Greys initializer.
        pass
    else:
        raise RuntimeError('Design.swift: unknown Greys palette signature')

    if modern_ui:
        # Do not let Search's new Liquid Glass tab material cover a detected
        # site palette. It remains enabled as configured on uncolored pages.
        chrome_source = module_sources['AdaptiveChrome.swift']
        chrome_source = one(chrome_source,
            'struct AdaptiveChromeStyle: ViewModifier {',
            'struct AdaptiveChromeStyle: ViewModifier {\n    @Environment(\\.liquidTabs) private var inheritedLiquid', design_path)
        chrome_source = one(chrome_source,
            '            .environment(\\.greys, live.palette?.greys ?? greys)',
            '''            .environment(\\.greys, live.palette?.greys ?? greys)
            .environment(\\.liquidTabs, live.palette == nil ? inheritedLiquid : false)''', design_path)
        module_sources['AdaptiveChrome.swift'] = chrome_source

    # All anchors and upstream palette signatures passed. Write only changed
    # files, so a repeated patch is deterministic and doesn't reset mtimes.
    for name, content in changes.items():
        path = paths[name]
        if path.read_text(encoding='utf8') != content:
            path.write_text(content, encoding='utf8')
    for name, content in module_sources.items():
        target = root / name
        if not target.is_file() or target.read_text(encoding='utf8') != content:
            target.write_text(content, encoding='utf8')
    print('Applied Search Adaptive Chrome v0.12.1 (9 integration files + 2 modules).')
    print('Enable before launch: defaults write com.officecommun.search adaptive.chrome.enabled -bool true')


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('repo', type=Path)
    args = cli.parse_args()
    try:
        apply(args.repo.resolve(), Path(__file__).resolve().parent)
    except Exception as err:
        print(f'Search Adaptive: upstream changed; stopped safely: {err}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
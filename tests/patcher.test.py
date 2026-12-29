"""Self-contained non-macOS tests for the overlay's safety and idempotence.

Fixture includes the specific upstream anchors. The complete production Search
source still needs a macOS Swift/Xcode compile (this test doesn't replace it).
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apply_mod import apply

KIT = Path(__file__).resolve().parents[1]
SOURCES = {
'Tab.swift': '''    func didCommit() {
        popupGesture.clear()
    }
    @Published private(set) var cover: NSImage?
    func show(_ next: InternalPage, stepping: Bool = true) {
    }
    func forget() {
        address = nil
    }
    void test() {
        controller.add(dusk, contentWorld: Web.world, name: DuskRelay.name)
        add(ScrollRelay.script, .atDocumentEnd, mainFrameOnly: true, in: Web.world)
        let controller = web.configuration.userContentController
        Web.release(controller)
        controller.removeAllUserScripts()
    }
''',
'App.swift': '''let tint = (fullscreenTab != nil ? Color.black : cards ? Palette.frame : Palette.ground)
            Omnibox(browser: browser, over: !(browser.active?.isBlank ?? true))
            Page(tab: tab, corner: cards ? Metrics.cardRadius : 0, browser: browser)
            stage
                .modifier(CardEdge(on: cards && !browser.prefs.splitView))
                .padding(.leading, sideOnRight ? farGap + panelRoom : 0)
                TabBar(browser: browser)
                    .transition(.move(edge: .top).combined(with: .opacity))
            .overlay { field }''',
'Side.swift': '''struct SideBar: View {
        .environment(\\.greys, greys)
        .frame(width: width)
                landing ? greys.hover : onFrame ? Palette.frame : Palette.ground
if !onFrame { Rectangle().fill(Palette.hairline).frame(width: 1) }
}
private struct SideRow: View, Equatable {
    @Environment(\\.greys) private var greys
    private var colour: Color {
        if live { return Palette.ink }
        let colour = hovering ? Palette.ink.opacity(0.7) : Palette.muted
        return putAway ? colour.opacity(0.45) : colour
    }
}
struct Door: View {
    @Environment(\\.greys) private var greys
                .foregroundStyle(on ? Palette.ink : (hovering ? Palette.ink.opacity(0.7) : Palette.muted))
}
struct Quiet: View {
    @Environment(\\.greys) private var greys
            .foregroundStyle(hovering ? Palette.ink.opacity(0.7) : Palette.faint)
}
''',
'TabBar.swift': '''struct TabBar: View {
                        Image(systemName: "plus")
                            .font(.system(size: 10, weight: .medium))
                            .foregroundStyle(Palette.muted)
                            .frame(width: 15, height: 15)
                            .padding(.horizontal, 7)
                            .padding(.vertical, 6)
                            .contentShape(RoundedRectangle(cornerRadius: 9, style: .continuous))
                            .background(
                                RoundedRectangle(cornerRadius: 9, style: .continuous)
                                    .fill(plussed ? Palette.hover : .clear)
                            )
        .animation(Motion.settle, value: browser.tabs.map(\\.id))
    }

    // MARK: - the spaces, one above the other
}
private struct TabPill: View, Equatable {
    @Environment(\\.tabShortcutNumbers) private var shortcutNumbers
    private var ground: some View {
        Rectangle().fill(pinned ? Palette.pinLive : Palette.wash)
            .fill(Palette.wash)
            .fill(Palette.hover)
            .fill(Palette.wash.opacity(0.55))
    }
    private var colour: Color {
        if live { return Palette.ink }
        return hovering ? Palette.ink.opacity(0.7) : Palette.muted
    }
}
/// The address, inside its own tab.
''',
'Omnibox.swift': '''struct Omnibox: View {
    init() {
        self.typing = browser.typing
        self.over = over
    }
    var body: some View {
        Text("x")
        .allowsHitTesting(browser.fieldShowing)
    }
                        .fill(Palette.ground.opacity(0.74))
                        .fill(Palette.ground)
                        refused ? Color.red.opacity(0.35) : Palette.hairline,
        .background(Palette.ground, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
    }
    struct Row: View {
                    .foregroundStyle(Palette.ink)
                    .foregroundStyle(Palette.muted)
                    .fill(Palette.wash)
                    .fill(Palette.hover)
    }
}
private struct SiteIcon: View {
                .foregroundStyle(Palette.muted)
}
private struct SiteChip: View {
                .foregroundStyle(Palette.ink)
        .background(Palette.wash, in: RoundedRectangle(cornerRadius: 7, style: .continuous))
}
private struct SiteOfferRow: View {
                .foregroundStyle(Palette.ink)
                .foregroundStyle(Palette.muted)
                .strokeBorder(Palette.hairline, lineWidth: 1)
                .fill(Palette.hover)
}
/// The breath under the field:
struct AddressField: NSViewRepresentable {
        field.textColor = Palette.NS.ink
        field.placeholderAttributedString = Self.placeholder(words)
    private static func placeholder(_ words: String) -> NSAttributedString {
                .foregroundColor: NSColor(Palette.ink.opacity(0.3)),
    }
    func updateNSView(_ field: Field, context: Context) {
        let coordinator = context.coordinator
        coordinator.browser = browser
        field.placeholderAttributedString = Self.placeholder(words)
    }
}
''',
'Updater.swift': '''    func checkIfDue(then say: @escaping (String) -> Void) {
        self.say = say
        Swap.sweep()
    }
    private func checkIfDue() {
    }
    func checkByHand() {
    }
    func check(then done: @escaping (Release?) -> Void) {
            done(found)
            guard !installsOnItsOwn else { take(found); return }
    }
    func install() {
    }
    private func take(_ release: Release) {
    }
''',
 'Settings.swift': '''    @ViewBuilder
    private func section(_ page: Page) -> some View {
        switch page {
        case .keyboard:
            groups(of: page)
        default:
            groups(of: page)
        }
    }
''',
'Stage.swift': '''struct Page: View {
    var corner: CGFloat = 0
    /// The window, for a tab showing one of Search's own pages
    var browser: Browser?
    func body() {
        WebStage(page: !tab.isWeb || tab.asleep || tab.floating ? nil : tab.web, corner: corner)
    }
}
struct WebStage: NSViewRepresentable {
    let page: NSView?
    var corner: CGFloat = 0
    func updateNSView(_ view: StageView, context: Context) {
        view.corner = corner
        view.show(page)
    }
}
final class StageView: NSView {
    var corner: CGFloat = 0 {
        didSet {
            guard corner != oldValue else { return }
            wantsLayer = true
            layer?.cornerRadius = corner
            layer?.cornerCurve = .continuous
            layer?.masksToBounds = corner > 0
        }
    }
    override func layout() {
        super.layout()
        settle()
    }
}
''',
'Fold.swift': '''    private var shownPages: [WKWebView] {
        guard let active else { return [] }
        let tabs = activeSplit.map { pair in pair.tabs.compactMap { id in tabs.first { $0.id == id } } } ?? [active]
        return tabs.compactMap { $0.isWeb && !$0.asleep && !$0.floating ? $0.built : nil }
    }
''',
'Design.swift': '''struct Greys {
    let wash: Color
    let hover: Color
    let tile: Color
    let pinLive: Color
}'''
}


def updated_upstream_fixture():
    """Small fixtures reproducing Search's November 2026 UI restructuring.

    The old fixture remains supported for users building older upstream
    commits; do not copy large copyrighted upstream source files here.
    """
    newer = dict(SOURCES)
    side = newer['Side.swift']
    side = side.replace(
        '                landing ? greys.hover : onFrame ? Palette.frame : Palette.ground',
        '                onFrame ? Palette.frame : Palette.ground\n                if landing { greys.hover }'
    )
    side = side.replace(
        '''    private var colour: Color {
        if live { return Palette.ink }
        let colour = hovering ? Palette.ink.opacity(0.7) : Palette.muted
        return putAway ? colour.opacity(0.45) : colour
    }''',
        '''    private var colour: Color {
        if live || prefs.highContrastText {
            return putAway ? Palette.ink.opacity(0.45) : Palette.ink
        }
        let colour = hovering ? Palette.ink.opacity(0.7) : greys.muted
        return putAway ? colour.opacity(0.45) : colour
    }'''
    )
    side = side.replace(
        '.foregroundStyle(hovering ? Palette.ink.opacity(0.7) : Palette.faint)',
        '.foregroundStyle(hovering ? Palette.ink.opacity(0.7) : greys.faint)'
    )
    newer['Side.swift'] = side
    bar = newer['TabBar.swift']
    bar = bar.replace(
        r'    @Environment(\.tabShortcutNumbers) private var shortcutNumbers',
        r'    @Environment(\.tabShortcutNumbers) private var shortcutNumbers'
        '\n' r'    @Environment(\.greys) private var greys'
    )
    bar = bar.replace(
        '''    private var ground: some View {
        Rectangle().fill(pinned ? Palette.pinLive : Palette.wash)
            .fill(Palette.wash)
            .fill(Palette.hover)
            .fill(Palette.wash.opacity(0.55))
    }''',
        '''    private var ground: some View {
        Rectangle().fill(pinned ? greys.pinLive : greys.wash)
            .fill(greys.wash)
            .fill(greys.hover)
            .fill(greys.tile)
        RoundedRectangle(cornerRadius: 9)
            .strokeBorder(Palette.ink.opacity(0.35), lineWidth: 1)
    }'''
    )
    bar = bar.replace(
        '''    private var colour: Color {
        if live { return Palette.ink }
        return hovering ? Palette.ink.opacity(0.7) : Palette.muted
    }''',
        '''    private var colour: Color {
        if live || prefs.highContrastText { return Palette.ink }
        return hovering ? Palette.ink.opacity(0.7) : greys.muted
    }'''
    )
    newer['TabBar.swift'] = bar
    newer['Design.swift'] = '''struct Greys {
    let wash: Color
    let hover: Color
    let tile: Color
    let pinLive: Color
    let washOnTile: Color
    let hoverOnTile: Color
    let muted: Color
    let faint: Color
}'''
    return newer



def compact_upstream_fixture():
    """Minimal new anchors from Search 1.0.26; real source also runs in CI."""
    newer = updated_upstream_fixture()
    newer['App.swift'] = '''                cards ? Palette.frame : Palette.ground
                .modifier(CardClip(card: cardInsets, corner: cardCorner))
            Omnibox(browser: browser, over: true, high: browser.prefs.fieldOnWindow)
                Omnibox(browser: browser, over: !(browser.active?.isBlank ?? true),
                        high: browser.prefs.newTabFieldHigh && (browser.active?.isBlank ?? true))
                TabBar(browser: browser)
                    .transition(.move(edge: .top).combined(with: .opacity))
            .overlay { field }'''
    newer['Side.swift'] = newer['Side.swift'].replace(
        'if !onFrame { Rectangle().fill(Palette.hairline).frame(width: 1) }',
        '''            if Self.edgeLine(onFrame: onFrame, onGlass: browser.glassUnder,
                             homeBehind: browser.homeBehindChrome, folded: browser.folded) {
                Rectangle().fill(Palette.hairline).frame(width: 1)
            }'''
    ).replace(
        '.foregroundStyle(on ? Palette.ink : (hovering ? Palette.ink.opacity(0.7) : Palette.muted))',
        '.foregroundStyle(on ? Palette.ink : (hovering ? Palette.ink.opacity(0.7) : greys.muted))'
    )
    newer['TabBar.swift'] = newer['TabBar.swift'].replace(
        'Rectangle().fill(pinned ? greys.pinLive : greys.wash)',
        'Rectangle().fill(pinned ? greys.pinLive : (liquid ? Color.clear : compact ? greys.markLive : greys.wash))'
    )
    newer['Design.swift'] = newer['Design.swift'].replace(
        '    let pinLive: Color', '    let pinLive: Color\n    let markLive: Color'
    )
    newer['Omnibox.swift'] = newer['Omnibox.swift'].replace(
        '.fill(Palette.ground.opacity(0.74))',
        '.fill(Palette.ground.opacity(browser.prefs.fieldHidesPage ? 1 : 0.74))'
    ).replace(
        'Self.placeholder(words)', 'Self.placeholder(words, size: size)'
    ).replace(
        'func placeholder(_ words: String)', 'func placeholder(_ words: String, size: CGFloat)'
    )
    return newer



def blended_upstream_fixture():
    """Search 1.0.28 adds HomeBlend and PanelGround on native surfaces."""
    newer = compact_upstream_fixture()
    newer['App.swift'] = newer['App.swift'].replace(
        '                cards ? Palette.frame : Palette.ground',
        '''            if browser.homeCanShow {
                HomeBlend(mix: browser.washMix, atRest: browser.homeBehindChrome) {
                    cards ? Palette.frame : Palette.ground
                } home: {
                    HomeBackground()
                }
            } else {
                cards ? Palette.frame : Palette.ground
            }'''
    )
    newer['Side.swift'] = newer['Side.swift'].replace(
        '                onFrame ? Palette.frame : Palette.ground\n                if landing { greys.hover }',
        '''                if browser.homeCanShow && !browser.folded {
                    HomeBlend(mix: browser.washMix, atRest: overHome) {
                        if browser.columnGround { onFrame ? Palette.frame : Palette.ground }
                    } home: {
                        Palette.ground.opacity(HomeBackground.chromeTint)
                    }
                } else if browser.columnGround {
                    onFrame ? Palette.frame : Palette.ground
                }
                if landing { greys.hover }'''
    )
    panel = 'PanelGround(glassy: browser.glassy, style: browser.prefs.glassStyle, cornerRadius: 14)'
    newer['Omnibox.swift'] = newer['Omnibox.swift'].replace(
        '                        .fill(Palette.ground)', '                    ' + panel
    ).replace(
        '        .background(Palette.ground, in: RoundedRectangle(cornerRadius: 14, style: .continuous))',
        '        .background { ' + panel + ' }'
    )
    newer['Design.swift'] = newer['Design.swift'].replace('    let faint: Color', '    let faint: Color\n    var bold = false')
    newer['Settings.swift'] += '''
    var body: some View {
        Group {
            if asTab { tabbed } else { card }
        }
        .onChange(of: browser.settingsFind) { _, _ in finding = true }
        .onChange(of: page) { _, page in if page == .whatsNew { sawNews() } }
    }
    @ViewBuilder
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
    }
    @ViewBuilder
    private func after(_ item: SettingsItem, searched: Bool) -> some View {
        EmptyView()
    }
'''
    return newer


def arc_upstream_fixture():
    """Search 1.0.30 adds an independent Arc sidebar environment and row style."""
    newer = blended_upstream_fixture()
    newer['Side.swift'] = newer['Side.swift'].replace(
        '        .environment(\\.greys, greys)\n        .frame(width: width)',
        '        .environment(\\.greys, greys)\n        .environment(\\.arcSidebar, arc)\n        .frame(width: width)'
    ).replace(
        '''    private var colour: Color {
        if live || prefs.highContrastText {
            return putAway ? Palette.ink.opacity(0.45) : Palette.ink
        }
        let colour = hovering ? Palette.ink.opacity(0.7) : greys.muted
        return putAway ? colour.opacity(0.45) : colour
    }''',
        '''    private var ink: Color {
        if live || prefs.highContrastText { return Palette.ink }
        if isArc {
            return hovering ? Palette.ink.opacity(0.92) : Palette.ink.opacity(0.76)
        }
        return hovering ? Palette.ink.opacity(0.7) : greys.muted
    }'''
    ).replace(
        '            .foregroundStyle(hovering ? Palette.ink.opacity(0.7) : greys.faint)',
        '            .foregroundStyle(arc ? (hovering ? Palette.ink.opacity(0.92) : Palette.ink.opacity(0.68))\n                             : (hovering ? Palette.ink.opacity(0.7) : greys.faint))'
    )
    newer['Side.swift'] += '''
                Rectangle().fill(liquid ? Color.clear
                                 : isArc ? (scheme == .dark ? Color.white.opacity(0.16) : Color.white.opacity(0.92))
                                 : greys.bold ? Palette.ground : greys.wash)
                .fill(isArc ? (scheme == .dark ? Color.white.opacity(0.07) : Color.black.opacity(0.045)) : greys.hover)
'''
    # Production ContentView now has a long chain of overlays, appearance
    # updates and window notifications. Exercise the exact split boundaries.
    newer['App.swift'] = newer['App.swift'].replace(
        '            .overlay { field }',
        '''struct ContentView: View {
    var body: some View {
        let _ = Bench.count("content")
        window_
            .overlay { field }
            .overlay { panels }
            .overlay { switcherOverlay }
            .background(windowSetup)
            .onChange(of: browser.prefs.sidebar) { _, _ in }
            .onChange(of: browser.prefs.glassPages) { _, _ in }
            .onReceive(NotificationCenter.default.publisher(for: NSApplication.didResignActiveNotification)) { _ in }
            .onReceive(NotificationCenter.default.publisher(for: NSWindow.willEnterFullScreenNotification)) { _ in }
            .onChange(of: browser.fieldShowing) { _, showing in }
        .onAppear { watchKeys() }
    }
}'''
    )
    newer['Omnibox.swift'] = newer['Omnibox.swift'].replace(
        '        self.typing = browser.typing\n        self.over = over',
        '        self.typing = browser.typing\n        self.prefs = browser.prefs\n        self.over = over'
    ).replace(
        '                    PanelGround(glassy: browser.glassy, style: browser.prefs.glassStyle, cornerRadius: 14)',
        '                    PanelGround(glassy: browser.glassy, style: browser.prefs.glassStyle, cornerRadius: 14 * scale)\n                        .opacity(1 - clarity * 0.7)'
    )
    return newer


def swipe_upstream_fixture():
    """Search 1.0.31 moves the field with space swipes and centralizes row fills."""
    newer = arc_upstream_fixture()
    newer['App.swift'] = newer['App.swift'].replace(
        '.overlay { field }', '.overlay { SwipeSided(side: browser.aheadDrawn) { _ in field } }')
    newer['Side.swift'] = newer['Side.swift'].replace(
        '''Rectangle().fill(liquid ? Color.clear
                                 : isArc ? (scheme == .dark ? Color.white.opacity(0.16) : Color.white.opacity(0.92))
                                 : greys.bold ? Palette.ground : greys.wash)''',
        'Rectangle().fill(liquid ? Color.clear : greys.sidebarRowLive(arc: isArc, dark: scheme == .dark))'
    ).replace(
        '.fill(isArc ? (scheme == .dark ? Color.white.opacity(0.07) : Color.black.opacity(0.045)) : greys.hover)',
        '.fill(greys.sidebarRowHover(arc: isArc, dark: scheme == .dark))'
    )
    return newer


def write_fixture(root, fixture=SOURCES):
    src = root/'Sources'/'Search'
    src.mkdir(parents=True)
    for name,data in fixture.items(): (src/name).write_text(data)
    return src


def check():
    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo)
        apply(repo,KIT)
        first={p.name:p.read_bytes() for p in src.glob('*.swift')}
        assert 'AdaptiveChromeStyle' in first['Side.swift'].decode()
        assert 'self.tabs.first' in first['Fold.swift'].decode()
        assert 'adaptiveSearchScrim' in first['Omnibox.swift'].decode()
        assert 'AdaptiveChromeLive.shared' in first['Omnibox.swift'].decode()
        assert 'AdaptiveChromeSearchContext' in first['App.swift'].decode()
        assert 'AdaptiveChromePalette' in first['AdaptiveChrome.swift'].decode()
        chrome = first['AdaptiveChrome.swift'].decode()
        assert 'Self.remembered' not in chrome
        assert 'AdaptiveChromeReport.forSurface(' in chrome
        assert 'launching: browser.launching' not in chrome
        assert 'isWeb: tab?.isWeb == true && tab?.page == nil' in chrome
        assert 'isWeb ? report : Self()' in chrome
        assert 'browser.active === tab' in chrome
        assert 'resetAdaptiveChromeForNativePage()' in first['Tab.swift'].decode()
        assert 'AdaptiveChromeNewTabLabel(hovering: plussed)' in first['TabBar.swift'].decode()
        assert 'adaptive?.hover ?? Palette.hover' in chrome
        assert 'tab.built === web' in chrome
        assert 'adaptiveLive.palette ?? adaptive' not in first['Omnibox.swift'].decode()
        assert 'Greys(wash: active, hover: hover, tile: tile, pinLive: pin)' in first['AdaptiveChrome.swift'].decode()
        assert 'washOnTile: active' not in first['AdaptiveChrome.swift'].decode()
        assert 'shade: AdaptiveChrome.parse(shade)' in first['Tab.swift'].decode()
        assert 'Search Adaptive v0.12.1' in first['Tab.swift'].decode()
        assert 'AdaptiveSettingsPanel(browser: browser)' in first['Settings.swift'].decode()
        assert 'Card { AdaptiveSettingsPanel(browser: browser) }' in first['Settings.swift'].decode()
        assert 'Card { AdaptiveUpdateSettingsPanel() }' in first['Settings.swift'].decode()
        assert 'AdaptiveChromeTopEdge' not in first['App.swift'].decode()
        assert '.padding(.top, AdaptiveChrome.roundedTop' not in first['App.swift'].decode()
        assert 'SettingRow(icon: "paintbrush"' in first['AdaptiveSettings.swift'].decode()
        assert 'Switch(on: $options.enabled)' in first['AdaptiveSettings.swift'].decode()
        assert 'AdaptiveChromeTopShade' in first['App.swift'].decode()
        assert 'AdaptiveSettings' in first['AdaptiveSettings.swift'].decode()
        assert 'topCornersOnly' in first['Stage.swift'].decode()
        assert 'layerMinXMaxYCorner' in first['Stage.swift'].decode()
        assert 'isGeometryFlipped' in first['Stage.swift'].decode()
        assert 'if corner > 0 { updateCornerMask() }' in first['Stage.swift'].decode()
        assert 'AdaptiveChromePageCorners' in first['App.swift'].decode()
        assert 'AdaptiveChromeTopCornerCutouts(browser: browser)' in first['App.swift'].decode()
        # The cutouts must be hosted by TabBar, which Search paints above
        # WKWebView; a stage-attached overlay is invisible on some pages.
        app_source = first['App.swift'].decode()
        assert '.clipShape(AdaptiveChromePageCorners(radius:' in app_source
        assert 'TabBar(browser: browser)\n                    .overlay(alignment: .bottom)' in app_source
        assert 'AdaptiveChrome.roundedTop && !cards && browser.activeSplit == nil' in app_source
        assert '!browser.prefs.splitView && fullscreenTab == nil' not in app_source

        assert '.offset(y: Metrics.cardRadius)' in app_source
        assert app_source.index('AdaptiveChromeTopCornerCutouts(browser: browser)') > app_source.index('TabBar(browser: browser)')
        assert 'ROUND DEBUG' in first['AdaptiveChrome.swift'].decode()
        assert 'if options.debug { Color.pink }' in first['AdaptiveChrome.swift'].decode()
        assert 'struct AdaptiveChromeCornerCutoutShape: Shape' in first['AdaptiveChrome.swift'].decode()
        assert 'AdaptiveChromeSurface(browser: browser, fallback: Palette.ground)' in first['AdaptiveChrome.swift'].decode()
        assert '.padding(.top, chrome.height)' not in first['App.swift'].decode()
        assert 'AdaptiveChromePageCorners: Shape' in first['AdaptiveChrome.swift'].decode()
        assert 'browser.peekInFront' in first['AdaptiveChrome.swift'].decode()
        assert 'Color.black.opacity(0.22)' in first['AdaptiveChrome.swift'].decode()
        assert 'updateChecksEnabled' in first['Updater.swift'].decode()
        assert 'Check for a compatible Search Adaptive update' in first['Updater.swift'].decode()
        assert 'if AdaptiveChrome.installed' in first['Updater.swift'].decode()
        apply(repo,KIT)
        second={p.name:p.read_bytes() for p in src.glob('*.swift')}
        assert first==second,'Second application changed the source'
    # The exact Side/TabBar restructuring that broke builds against
    # driceroland/Search 1323fdc and later must still apply safely.
    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo, updated_upstream_fixture())
        apply(repo, KIT)
        first={p.name:p.read_bytes() for p in src.glob('*.swift')}
        side=first['Side.swift'].decode()
        bar=first['TabBar.swift'].decode()
        assert 'AdaptiveChromeSurface(browser: browser, fallback: onFrame ? Palette.frame : Palette.ground)' in side
        assert 'if landing { greys.hover }' in side
        assert 'self.tabs.first' in first['Fold.swift'].decode()
        assert 'prefs.highContrastText' in side
        assert 'adaptive?.muted ?? greys.muted' in side
        assert 'adaptive?.muted ?? greys.faint' in side
        assert 'Rectangle().fill(pinned ? greys.pinLive : greys.wash)' in bar
        assert '.strokeBorder((adaptive?.ink ?? Palette.ink).opacity(0.35)' in bar
        assert 'adaptive?.muted ?? greys.muted' in bar
        assert 'washOnTile: active, hoverOnTile: hover' in first['AdaptiveChrome.swift'].decode()
        assert 'faint: muted.opacity(0.62)' in first['AdaptiveChrome.swift'].decode()
        apply(repo, KIT)
        assert first=={p.name:p.read_bytes() for p in src.glob('*.swift')}


    # Search 1.0.26 adds a glass-aware sidebar edge and compact live tabs.
    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo, compact_upstream_fixture())
        apply(repo, KIT)
        first={p.name:p.read_bytes() for p in src.glob('*.swift')}
        side=first['Side.swift'].decode()
        bar=first['TabBar.swift'].decode()
        chrome=first['AdaptiveChrome.swift'].decode()
        assert 'Self.edgeLine(onFrame: onFrame, onGlass: browser.glassUnder,' in side
        assert 'folded: browser.folded) && !AdaptiveChrome.enabled' in side
        assert 'compact ? greys.markLive : greys.wash' in bar
        assert 'markLive: dark ? pin : active' in chrome
        assert 'washOnTile: active, hoverOnTile: hover' in chrome
        assert 'live.palette == nil ? inheritedLiquid : false' in chrome
        assert 'AdaptiveChromeNewTabLabel(hovering: plussed)' in bar
        assert 'isWeb ? report : Self()' in chrome
        assert 'launching: browser.launching' not in chrome
        assert 'AdaptiveChromeTopCornerCutouts(browser: browser)' in first['App.swift'].decode()
        apply(repo, KIT)
        assert first=={p.name:p.read_bytes() for p in src.glob('*.swift')}


    # 1.0.28: both HomeBlend regular branches are tinted, while native
    # Home and glass fallback remain intact. Search and list use one palette.
    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo, blended_upstream_fixture())
        apply(repo, KIT)
        first={p.name:p.read_bytes() for p in src.glob('*.swift')}
        app=first['App.swift'].decode()
        side=first['Side.swift'].decode()
        omni=first['Omnibox.swift'].decode()
        chrome=first['AdaptiveChrome.swift'].decode()
        assert app.count('AdaptiveChromeSurface(browser: browser, fallback: cards ? Palette.frame : Palette.ground)') == 2
        assert 'HomeBlend(mix: browser.washMix, atRest: browser.homeBehindChrome)' in app
        assert 'HomeBackground()' in app
        assert side.count('AdaptiveChromeSurface(browser: browser, fallback: onFrame ? Palette.frame : Palette.ground)') == 2
        assert 'Palette.ground.opacity(HomeBackground.chromeTint)' in side
        settings = first['Settings.swift'].decode()
        assert 'var body: AnyView {\n        AnyView(Group {' in settings
        assert 'if asTab { tabbed } else { card }' in settings
        assert '.onChange(of: browser.settingsFind)' in settings
        assert '.onChange(of: page) { _, page in if page == .whatsNew { sawNews() } })' in settings
        assert 'Card { AdaptiveSettingsPanel(browser: browser) }' in settings
        assert 'private func pageControl(_ item: SettingsItem) -> AnyView' in settings
        assert 'case .general: return AnyView(generalControl(item.id))' in settings
        assert 'case .appearance: return AnyView(appearanceControl(item.id))' in settings
        assert 'case .passwords, .privacy: return AnyView(keptControl(item.id))' in settings
        assert 'private func after(_ item: SettingsItem, searched: Bool) -> AnyView' in settings
        assert 'AnyView(adaptiveAfterContent(item, searched: searched))' in settings
        assert omni.count('if let palette = actualAdaptive {') == 2
        assert omni.count('.fill(palette.searchField)') == 2
        assert omni.count('PanelGround(glassy: browser.glassy, style: browser.prefs.glassStyle, cornerRadius: 14)') == 2
        assert 'private var actualAdaptive: AdaptiveChromePalette? { adaptiveLive.palette }' in omni
        assert 'isWeb ? report : Self()' in chrome
        assert 'launching: browser.launching' not in chrome
        assert 'AdaptiveChromeNewTabLabel(hovering: plussed)' in first['TabBar.swift'].decode()
        assert 'AdaptiveChromeTopShade' in app
        assert 'AdaptiveChromeTopCornerCutouts(browser: browser)' in app
        apply(repo, KIT)
        assert first=={p.name:p.read_bytes() for p in src.glob('*.swift')}

    # 1.0.30: Arc layout and colours must coexist with site-aware palettes.
    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo, arc_upstream_fixture())
        apply(repo, KIT)
        first={p.name:p.read_bytes() for p in src.glob('*.swift')}
        app=first['App.swift'].decode()
        for helper in ('adaptiveWindowLayers', 'adaptiveWindowChrome',
                       'adaptiveWindowAppearance', 'adaptiveWindowEvents',
                       'adaptiveWindowScreenEvents'):
            assert f'private var {helper}: some View' in app
        assert app.count('Bench.count("content")') == 1
        assert app.index('AdaptiveChromeTopShade') < app.index('.overlay { field }') < app.index('.overlay { panels }')
        assert app.index('.background(windowSetup)') < app.index('.onChange(of: browser.prefs.sidebar)')
        assert app.index('didResignActiveNotification') < app.index('willEnterFullScreenNotification')
        assert app.index('willEnterFullScreenNotification') < app.index('.onChange(of: browser.fieldShowing)')
        assert 'var body: some View {\n        let _ = Bench.count("content")\n        adaptiveWindowScreenEvents' in app
        side=first['Side.swift'].decode()
        assert '.environment(\\.arcSidebar, arc)' in side
        assert 'if isArc {' in side
        assert 'return hovering ? ink.opacity(0.92) : ink.opacity(0.76)' in side
        assert 'adaptive?.active ?? (scheme == .dark ? Color.white.opacity(0.16)' in side
        assert 'adaptive?.hover ?? (scheme == .dark ? Color.white.opacity(0.07)' in side
        assert 'arc ? (hovering ? (adaptive?.ink ?? Palette.ink).opacity(0.92)' in side
        omni=first['Omnibox.swift'].decode()
        assert 'self.prefs = browser.prefs' in omni
        assert 'RoundedRectangle(cornerRadius: 14 * scale, style: .continuous).fill(palette.searchField)' in omni
        assert 'cornerRadius: 14 * scale)\n                            .opacity(1 - clarity * 0.7)' in omni
        apply(repo, KIT)
        assert first=={p.name:p.read_bytes() for p in src.glob('*.swift')}

    # 1.0.31: keep the swipe wrapper and the original native fill fallback.
    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo, swipe_upstream_fixture())
        apply(repo, KIT)
        first={p.name:p.read_bytes() for p in src.glob('*.swift')}
        app=first['App.swift'].decode()
        side=first['Side.swift'].decode()
        overlay='.overlay { SwipeSided(side: browser.aheadDrawn) { _ in field } }'
        assert app.count(overlay) == 1
        assert app.index('AdaptiveChromeTopShade') < app.index(overlay) < app.index('.overlay { panels }')
        assert 'private var adaptiveWindowScreenEvents: some View' in app
        assert 'liquid ? Color.clear : (adaptive?.active ?? greys.sidebarRowLive(arc: isArc, dark: scheme == .dark))' in side
        assert '.fill(adaptive?.hover ?? greys.sidebarRowHover(arc: isArc, dark: scheme == .dark))' in side
        apply(repo, KIT)
        assert first=={p.name:p.read_bytes() for p in src.glob('*.swift')}

    with TemporaryDirectory() as t:
        repo=Path(t)/'repo'
        src=write_fixture(repo)
        (src/'Updater.swift').write_text('changed upstream declaration')
        before={p.name:p.read_bytes() for p in src.glob('*.swift')}
        try:apply(repo,KIT)
        except RuntimeError:pass
        else:raise AssertionError('Broken upstream anchor did not fail')
        after={p.name:p.read_bytes() for p in src.glob('*.swift')}
        assert before==after,'Partially wrote sources before failing'
    print('PASS: legacy, November, Search 1.0.26, 1.0.28, 1.0.30 and 1.0.31 anchors, repeatable patch, fail-closed drift handling')

if __name__=='__main__':check()
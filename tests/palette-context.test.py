"""Exercise the actual Swift report policy, without building WebKit."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

source = (Path(__file__).resolve().parents[1] / 'AdaptiveChrome.swift').read_text()
policy = re.search(r'^struct AdaptiveChromeReport: Equatable \{.*?^\}', source, re.M | re.S)
assert policy, 'Missing production report definition'
resolver = re.search(r'    private func resolve\(_ next: AdaptiveChromeReport,.*?^    }', source, re.M | re.S)
assert resolver, 'Missing production live resolver'
assert 'browser.launching' not in resolver.group(0), 'Floating field must not override visible tab palette'
assert 'tab?.isWeb == true && tab?.page == nil' in resolver.group(0)
assert 'Self.remembered' not in source
assert source.count('AdaptiveChromeReport.shadesSearch(fieldShowing: browser.fieldShowing,') == 2, 'Both chrome overlays must share the blank-tab policy'
checks = r'''
let empty = AdaptiveChromeReport()
let pink = AdaptiveChromeReport(hex: "#ff77bb", dim: 0.22, source: "pixels")
let peach = AdaptiveChromeReport(hex: "#ffd9bc", source: "dom")
func resolve(_ report: AdaptiveChromeReport, web: Bool) -> AdaptiveChromeReport {
    AdaptiveChromeReport.forSurface(report, isWeb: web)
}
// An ordinary active page uses its own report, including modal shading.
assert(resolve(pink, web: true) == pink)
// Native pages never inherit a stale report, even in a floating composer.
assert(resolve(pink, web: false) == empty)
// Cmd-T, Cmd-L and Cmd-K over an existing web tab retain its palette.
// Search does not create a real tab until the floating field is submitted.
let dark = AdaptiveChromeReport(hex: "#17171d", source: "dom")
for _ in ["Cmd-T", "Cmd-L", "Cmd-K", "Escape"] {
    assert(resolve(dark, web: true) == dark)
    assert(resolve(peach, web: true) == peach)
    assert(resolve(dark, web: false) == empty)
}
assert(resolve(empty, web: true) == empty)
// A genuinely new, not-yet-reported website is neutral until its own report.
assert(resolve(empty, web: true) == empty)
assert(resolve(peach, web: true) == peach)
assert(resolve(empty, web: false) == empty)
// The new blank tab's field is always showing, but its canvas is not dimmed.
assert(!AdaptiveChromeReport.shadesSearch(fieldShowing: true, isBlank: true))
assert(!AdaptiveChromeReport.shadesSearch(fieldShowing: false, isBlank: true))
// Floating search over a loaded website or native page still shades its chrome.
assert(AdaptiveChromeReport.shadesSearch(fieldShowing: true, isBlank: false))
assert(!AdaptiveChromeReport.shadesSearch(fieldShowing: false, isBlank: false))
print("PASS: native, blank, floating new tab, per-page palette and search shading policy")
'''
with TemporaryDirectory() as temp:
    file = Path(temp) / 'main.swift'
    file.write_text(policy.group(0) + '\n' + checks)
    subprocess.run(['xcrun', 'swift', str(file)], check=True)

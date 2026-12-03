"""Exercise the actual Swift report policy, without building WebKit."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

source = (Path(__file__).resolve().parents[1] / 'AdaptiveChrome.swift').read_text()
policy = re.search(r'^struct AdaptiveChromeReport: Equatable \{.*?^\}', source, re.M | re.S)
assert policy, 'Missing production report definition'
checks = r'''
let empty = AdaptiveChromeReport()
let pink = AdaptiveChromeReport(hex: "#ff77bb", dim: 0.22, source: "pixels")
let peach = AdaptiveChromeReport(hex: "#ffd9bc", source: "dom")
func resolve(_ report: AdaptiveChromeReport, web: Bool, launching: Bool = false) -> AdaptiveChromeReport {
    AdaptiveChromeReport.forSurface(report, isWeb: web, launching: launching)
}
// An ordinary active page uses its own report, including modal shading.
assert(resolve(pink, web: true) == pink)
// Native pages never inherit a stale report, even in a floating composer.
assert(resolve(pink, web: false) == empty)
assert(resolve(pink, web: false, launching: true) == empty)
// Cmd-T on a website is neutral; Escape restores that site's own report.
assert(resolve(pink, web: true, launching: true) == empty)
assert(resolve(pink, web: true) == pink)
// A genuinely new, not-yet-reported website is neutral until its own report.
assert(resolve(empty, web: true) == empty)
assert(resolve(peach, web: true) == peach)
assert(resolve(empty, web: false) == empty)
print("PASS: native, blank, floating new tab and per-page palette policy")
'''
with TemporaryDirectory() as temp:
    file = Path(temp) / 'main.swift'
    file.write_text(policy.group(0) + '\n' + checks)
    subprocess.run(['xcrun', 'swift', str(file)], check=True)

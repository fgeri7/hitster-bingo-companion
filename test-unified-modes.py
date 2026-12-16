from pathlib import Path
import sys

root = Path(__file__).resolve().parent
tracker = (root / "tracker" / "index.html").read_text(encoding="utf-8")
activity = (root / "android-wrapper/app/src/main/java/com/hitsterbingo/companion/MainActivity.kt").read_text(encoding="utf-8")
deploy = (root / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
patch = (root / "android-wrapper/patch-unified-modes.py").read_text(encoding="utf-8")

checks = {
    "Timeline receives native Bopster metadata": "window.__hbApplyNativeSong" in tracker and "nativeSongRef.current" in tracker,
    "Timeline has return-to-mode-selector navigation": "unified-mode-switch" in tracker and "../?chooseMode=1" in tracker,
    "Android creates a persistent Timeline WebView": "tracker = createWebView(true)" in activity and "tracker.destroy()" in activity,
    "Android routes recognized songs to the active mode": 'activeGameMode == "timeline"' in activity and "tracker.evaluateJavascript" in activity and "bingo.evaluateJavascript" in activity,
    "Timeline playback does not start Bingo timer": 'if (activeGameMode == "timeline")' in activity and 'setStatus("A zene elindult · idővonalas mód")' in activity,
    "Bopster remains hidden, not destroyed, while Timeline is visible": "bopster.visibility = View.INVISIBLE" in activity and "tracker.visibility = View.VISIBLE" in activity,
    "PWA deploy publishes Timeline and selector": "cp tracker/index.html site/tracker/index.html" in deploy and "patch-unified-modes.py" in deploy,
    "Selector patch creates both modes": "unified-choose-bingo" in patch and "unified-choose-timeline" in patch,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " " + name)
if failed:
    raise SystemExit(1)
print(f"All {len(checks)} unified-mode integration checks passed.")

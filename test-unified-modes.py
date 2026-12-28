from pathlib import Path
import sys

root = Path(__file__).resolve().parent
tracker = (root / "tracker" / "index.html").read_text(encoding="utf-8")
activity = (root / "android-wrapper/app/src/main/java/com/hitsterbingo/companion/MainActivity.kt").read_text(encoding="utf-8")
deploy = (root / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
patch = (root / "android-wrapper/patch-unified-modes.py").read_text(encoding="utf-8")
physical_patch = (root / "android-wrapper/patch-physical-mode.py").read_text(encoding="utf-8")

checks = {
    "Timeline receives native Bopster metadata": "window.__hbApplyNativeSong" in tracker and "nativeSongRef.current" in tracker,
    "Android creates a persistent Timeline WebView": "tracker = createWebView(true)" in activity and "tracker.destroy()" in activity,
    "Android routes recognized songs to the active mode": 'activeGameMode == "timeline"' in activity and "tracker.evaluateJavascript" in activity and "bingo.evaluateJavascript" in activity,
    "Redundant Timeline mode-switch button is removed": "unified-mode-switch" not in tracker,
    "Timeline playback status has no Bingo timer wording": "indul a 25 másodperc" not in (root / "android-wrapper/app/src/main/assets/bridge-inject.js").read_text(encoding="utf-8"),
    "Timeline playback is gated by an active Timeline game, not Bingo category state": 'if (activeGameMode == "timeline") { if (trackerReady) tracker.evaluateJavascript("window.__hbTimelineCanPlay ? window.__hbTimelineCanPlay() : false")' in activity,
    "Timeline Next bypasses Bingo round preflight": 'if (activeGameMode == "timeline") bopster.evaluateJavascript("window.__hbNextSong' in activity,
    "Timeline reveal button routes to Bopster": 'activeGameMode == "timeline"' in activity and "__hbRevealCurrentSong" in activity,
    "Explicit Bopster reveal always transfers metadata": "An explicit reveal is a fresh transfer request" in (root / "android-wrapper/app/src/main/assets/bridge-inject.js").read_text(encoding="utf-8"),
    "Starting card can receive revealed Bopster metadata": 'phase === "starting_card"' in tracker and "submitStartingCard" in tracker and "nativeSongRef.current" in tracker,
    "Timeline starting-card metadata is passed across component scope": 'hb-timeline-native-song' in tracker and 'window.dispatchEvent(new CustomEvent("hb-timeline-native-song"' in tracker,
    "Timeline no longer calls child-local setStartCardForm from parent": "setStartCardForm(normalized)" not in tracker,
    "Native song is queued until the Timeline React handler mounts": "window.__hbPendingNativeSong" in tracker and "window.__hbTimelineApplyNativeSong" in tracker,
    "Bopster remains hidden, not destroyed, while Timeline is visible": "bopster.visibility = View.INVISIBLE" in activity and "tracker.visibility = View.VISIBLE" in activity,
    "PWA deploy publishes Timeline and selector": "cp tracker/index.html site/tracker/index.html" in deploy and "patch-unified-modes.py" in deploy,
    "Selector patch creates both modes": "unified-choose-bingo" in patch and "unified-choose-timeline" in patch,
    "Selector stays closed after Bingo mode is selected": 'localStorage.getItem("hb-bingo-mode-selected")==="1") close();' in patch and 'localStorage.setItem("hb-bingo-mode-selected","1")' in physical_patch,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " " + name)
if failed:
    raise SystemExit(1)
print(f"All {len(checks)} unified-mode integration checks passed.")

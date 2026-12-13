# Hitster Bingo Android shell

A single-screen Android WebView shell. Bopster Live runs as the top-level page; the complete Hitster Bingo PWA is embedded in a collapsible panel. The wrapper watches Bopster's visible Enhanced QR card and forwards matching track metadata to the Bingo game.

## First launch
1. Install the debug APK from the GitHub Actions artifact.
2. Sign in to Bopster inside the app if prompted. Android WebView does not share Chrome's cookies.
3. Open the Bingo panel and import the Bopster TXT playlist once. The PWA stores it locally and shares its metadata with the QR bridge.
4. Use Bopster Live's YouTube Conversion mode. The wrapper attempts to read Enhanced QR payloads; standard QR URLs can be matched against the imported playlist.

## Limits
Experimental, unofficial integration. No private Bopster endpoints or Spotify playback APIs are used. QR scanning depends on the QR data being present in a visible image/canvas/video and on Android WebView's BarcodeDetector support. A real-device test is still required; Bopster page changes may require bridge updates.

# Hitster Bingo Android app

The Android app is designed around one primary Hitster Bingo screen. Bopster Live runs as the music engine in a second WebView kept alive behind the game screen.

## Intended play flow

1. Open **Zene** to switch to Bopster Live.
2. In Bopster, choose a playlist. Use its digital playlist mode; scanning physical QR cards is not required.
3. Switch back with **Játék**.
4. Use the in-app **Lejátszás**, **Felfedés** and **Következő** controls during the round.
5. When the song is revealed in Bopster, the integration attempts to read the visible artist, title and year and transfers them to the Bingo round.

The physical Hitster Bingo boards/cards remain part of the tabletop game. Bopster supplies music playback; the companion manages the Bingo game.

## Integration boundary

Bopster's public guide documents playlist playback, Play Song, Reveal Song and next/previous song controls. It does not document a public integration API for third-party game controllers. The companion therefore controls the visible Bopster interface and reads the revealed card text. This is an experimental UI integration, not an official Bopster API integration, and may need adjustment if Bopster changes its interface.

No Bopster QR scanning or imported TXT playlist is required by this workflow. The app does not use a private Bopster endpoint or Spotify playback API.

## Build

The GitHub Actions workflow **Android APK** restores the embedded PWA, validates the JavaScript bridge and builds a debug APK. A successful build verifies compilation and packaging only; playback and metadata handoff still require a real-device test.

# Unified Hitster Platform — integration workspace

This branch is the isolated integration workspace for combining the existing Hitster Tracker and Hitster Bingo applications.

## Source projects (kept intact)
- Timeline game: https://github.com/fgeri7/hitster-tracker
- Bingo game + Android/Bopster companion: https://github.com/fgeri7/hitster-bingo-companion

## Product shape
One app shell with two selectable game modes:
- **Timeline** — preserve the existing Tracker rules, player roster/teams, tokens, timeline placement, steal window, reveal, win condition, saved game, and multiplayer room behavior.
- **Bingo** — preserve the existing Bingo rules, individual boards, category draw, timer, round finalization, private answers, and multiplayer room behavior.

## Shared Bopster service
The Android host owns one persistent Bopster WebView. Both game modes call a common native bridge for:
- play / next-track requests and confirmed playback transitions;
- card reveal and extraction of title, artist, and year;
- playback status and errors.

The game mode must not own or recreate the Bopster player. Switching modes must never destroy or reload the Bopster WebView. The Bingo implementation is the known-good reference for the bridge and must remain behaviorally unchanged while being extracted.

## Multiplayer and storage
The existing Firebase project is shared. Preserve the existing collections and security contracts during migration:
- Tracker: `rooms`
- Bingo: `bingoRooms`

Do not merge the schemas or reuse room IDs across modes. Mode selection happens before host/join, and the room namespace stays mode-specific until a separately tested migration is designed.

## Integration constraints
1. Keep both source repositories unchanged as rollback/reference points.
2. Keep the existing Bingo production branch and Android release untouched until the unified build passes.
3. Preserve the original Tracker game-state/storage schema; use a distinct storage key for the unified shell if namespacing is required.
4. A mode switch must preserve the inactive mode's in-memory state and must not stop Bopster playback.
5. The Tracker must receive Bopster card data through an explicit adapter; do not simulate a QR scan or scrape unrelated UI state.
6. No claim of completion until browser/PWA and Android builds pass and both modes are exercised with Bopster, including switching Timeline ↔ Bingo and host/client multiplayer.

## Current imported baseline
- `tracker/index.html` is an unmodified snapshot of the existing Tracker source.
- `tracker/manifest.json` is retained as a reference; the unified app will use one top-level manifest.
- Original source repositories remain the source of truth until migration is validated.

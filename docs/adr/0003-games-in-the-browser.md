# 3. Game import and analysis run in the browser
Date: Dec 15, 2026. Status: accepted.

**Decision.** Members type a Lichess or Chess.com username; games are fetched from the public APIs (Chess.com through a small `chesscom` edge proxy) and analysed by Stockfish (WebAssembly) on the member's device. No OAuth.
**Why.** No server compute costs at $4/month, nothing to store, nothing to sign into on another site.
**Costs.** Analysis speed depends on the member's phone. Stockfish is GPLv3, so its license ships with the app and the App Store build needs a legal check (APP-STORE.md).

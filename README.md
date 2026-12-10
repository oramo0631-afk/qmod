# Qmod

Custom Create-centered modpack for Minecraft **1.21.1 / NeoForge**, built with [packwiz](https://packwiz.infra.link/).
Plan and decisions: Claude Doc "Custom Modpack — Plan".

## Layout
- `pack.toml`, `index.toml` — pack manifest (packwiz)
- `mods/`, `resourcepacks/` — one `.pw.toml` per mod (source, version, hash, client/server side)
- `config/`, `kubejs/` — our configs and integration scripts (added as they're written)

## Rules
- Mods are added/updated with packwiz, never by dropping jars in.
- Client-only mods are marked `side = "client"` so the server never loads them.
- No secrets in this repo (no API keys, passwords or tokens).

## Status
v0.1.0 — mod list only; first boot test pending on Oscar's Mac (Prism Launcher).

## Changelog
- **0.1.1** (2026-12-09): first Mac test crashed at mod loading. Sodium pinned to 0.8.13 (0.8.14+ refuses Veil < 4.3.3, and Sable 2.0.6 bundles Veil 4.3.2; Sodium 0.8.15 needs Veil ≥ 4.5.3). TaCZ updated to 1.2.0-hotfix2 (bundles simplebedrockmodel 2.6.4). Removed duplicate CurseForge "[UNOFFICIAL] TaCZ NeoForge Port" 1.1.8 (the Modrinth TaCZ is the one that loads). Revisit Sodium when Sable ships a newer Veil.
- **0.1.2** (2026-12-09): first Mac test reached the menu. Added KubeJS Create (Northstar's KubeJS recipes need it). Distant Horizons 3.4.0 → 3.4.1. Create's pack entry now downloads from Modrinth (same 6.0.10 file). Known, not fixable in the pack: Northstar missing sound/some GeckoLib models, Sable Cars missing `car_frame_slab` models, Infinity's Create portal compat "outdated", DH warns Chunky pre-gen can leave LOD holes.
- **0.1.3** (2026-12-09): JVM crashed ~20 s into a world on the M1 Max: spark's async-profiler native lib segfaults on macOS arm64 (spark 1.10.124 is the latest for 1.21.1). Ships `config/spark/config.json` with `"backgroundProfiler": false`. spark stays for manual use; on a Mac start it with `/spark profiler start --engine java`.
- **0.1.4** (2026-12-09): MCA Reborn's "Where will your journey start?" screen (first join) would teleport each player to a village/structure, skipping the spawn hub. Ships `config/mca.json` with `launchIntoDestiny: false` and `allowDestinyTeleportation: false` (players can still customize their look once via MCA's destiny command). MCA's online AI chat and TTS are off by default and stay off. Removed duplicate AE2 entry (CurseForge copy of the same 19.2.20 jar).
- **0.1.5** (2026-12-09): 0.1.4 broke AE2: both AE2 entries pointed at the same jar, so removing one made packwiz-installer delete the shared file. `mods/ae2.pw.toml` touched so clients re-download it. Checked: no other entries share a filename.
- **0.1.6** (2026-12-09): **Mac client test passed** (M1 Max, 12 GB: menu in ~44 s, 95–115 fps with DH, 10+ min no crash). Ships `config/DistantHorizons.toml` with `enableGenericRendering = false` (DH's generic renderer throws an NPE on macOS and draws no LODs); marked `preserve = true` so it's only written on first install and players' own DH settings aren't overwritten.
- Lesson (0.1.4): before removing a duplicate `.pw.toml`, check the other entry doesn't share the same `filename`, or packwiz-installer deletes the shared jar.
- **0.2.0** (2026-12-09): first progression gates (light), `kubejs/server_scripts/qmod_gates.js`: IE hammer needs brass and light engineering blocks a precision mechanism; Mekanism infuser needs steel; AE2 inscriber needs a precision mechanism + Mekanism basic circuit; Northstar rocket station needs a Mekanism elite circuit + AE2 engineering processor; SFM manager needs a precision mechanism; Advanced Peripherals casing needs brass sheets; Big Cannons mount/builder and Aeronautics propeller bearings need Mekanism steel casings, the adjustable burner infused alloy. Not gated: ComputerCraft, TaCZ, Sable Cars, Ars Nouveau. Untested in game.
- **0.3.0** (2026-12-09): added Jurassic Reborn 1.4.2 (+ Citadel 2.7.1); GeckoLib entry now from Modrinth (same 4.9.6 jar). Gate: Reborn's basic circuit needs a Mekanism basic control circuit, so its whole DNA lab comes after Mekanism. Reborn has no wild dinosaur spawns on its own (needs its separate natural-spawning addon); fossils and amber still generate. Untested in game; 172 MB jar, watch load time and memory.
- **0.3.1** (2026-12-09): progression check harness added (`tools/harness`, not shipped). It found and we fixed: Big Cannons' Create steel mixing skipped IE (removed); cannons/aircraft only needed steel, not Mekanism (now also need infused alloy); Reborn cultivators skipped the circuit gate (now need a Reborn basic circuit). All milestones reachable without chest loot; all 7 gate leak tests hold. Sable Cars 1.5.0 crashes a dedicated server: server-side patch tool in `tools/sablecars-serverfix` (server boots with it; driving not yet tested); reported upstream.
- **0.3.2** (2026-12-09): fix "jurassicreborn requires jei 15 or above" at startup. Reborn marks JEI optional with an old key (`mandatory = false`) that NeoForge 1.21.1 ignores, so JEI is required on the client; the server-only harness missed it. Added JEI 19.76.1 (+ MezzConfig) next to EMI (EMI reads JEI's plugins). New `tools/harness/deps.py` checks every jar's declared dependencies for both sides; client and server sets now clean.
- **0.4.0** (2026-12-09): economy. Lightman's Currency (coins, banks, ATMs, player shops), Shoppers (NPC customers buy from player shops), Economy: Currency & Chunks (`lcftb-hook`, from Modrinth; the CurseForge copy blocks auto-download). Claims: 25 free chunks per team, then 1 gold coin per chunk, +50 copper every 25 chunks (LINEAR); no upkeep (all protection prices 0); wars off; 80% refund on unclaim. FTB Chunks `pvp_mode = never` (PvP only outside claims). Rejected: Lightman's Claim Chunk (365 downloads, jar named 'selvamod'). Harness: Sable Cars patch retries/validates its ASM download.

## Later / backlog
- **Distant Horizons generic rendering per OS.** Now: shipped `false` for everyone (preserved config), so Windows players also lose clouds/beacons in LODs. Options: (A) ship `true` (DH default) and tell Mac players to switch it off once in DH settings (Advanced → Graphics → Generic rendering); (B) KubeJS client script that detects macOS (`Minecraft.ON_OSX`) and turns it off via DH's config API — needs testing, may be blocked by KubeJS class filter. Also report the DH bug upstream (logs "not supported by Mac … will be disabled", then NPEs in `GlGenericObjectRenderer.preRender`). Drop all of this once DH fixes it.
- **Sable Cars bug report: on hold.** Draft written (cause: `@OnlyIn(CLIENT)` on payload `handle` methods; fix: move client code into a client-only handler class). Post it in the CurseForge comments (project 1547642) once signed in. Until fixed upstream, the server uses `tools/sablecars-serverfix`. Driving on a dedicated server still untested.

## Server setup (when the server goes live)

- Roads: create a server team and claim road chunks with it so nobody can build or grief there (`/ftbteams server create Roads`, then claim as that team). Server-team claims are protected and cost nothing.
- Prices live in `config/lc_ftb_hook-server.toml` (tenths of a copper: 1000 = 1 gold coin).

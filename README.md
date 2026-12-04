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

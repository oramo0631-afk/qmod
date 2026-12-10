# Progression check (test harness — not shipped to players)

`run.sh` boots the pack as a headless NeoForge server (server-side mods + KubeJS scripts), dumps every final recipe
and item/fluid tag (`zz_qmod_dump.js`, test-only), then `reach.py` works out what can be obtained starting from
gatherable items (worldgen blocks and their drops, mob drops, fishing, loot modifiers, water/lava, a short manual list
for mechanics in code). Chest/structure loot is tracked separately as "lucky finds".

Report (`last-report.md`):
- **Milestones**: each key item reachable / only via lucky loot / BLOCKED (with the missing link).
- **Gate leak tests**: with the prerequisite removed, the gated items must become unreachable.
- Limits: recipes that live in mod code (Reborn's DNA pipeline, AE2 meteorites, villager trades, portals) aren't
  modelled; recipe types without a machine mapping are assumed free (listed in the report). Final check stays in game.

Needs Java 21, ~6 GB RAM. Sable Cars is patched for the server with `tools/sablecars-serverfix` before the boot.

## Dependency check (client + server)

The recipe harness only boots a server, so client-only dependency problems slip past it. `deps.py` reads every jar's `neoforge.mods.toml` (including jar-in-jar) and checks required/incompatible dependencies the way NeoForge does (no `type` = required; old `mandatory` is ignored).

```
java -jar packwiz-installer-bootstrap.jar --bootstrap-no-update -g -s client file://$REPO/pack.toml   # in an empty dir
python3 -I tools/harness/deps.py <that dir>/mods client
python3 -I tools/harness/deps.py <server dir>/mods server
```

Run it after every mod add/update. 0.3.2: 0 problems on both sides.

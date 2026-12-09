# Sable Cars dedicated-server fix

Sable Cars 1.5.0 marks its network payload handlers `@OnlyIn(Dist.CLIENT)`. A dedicated server strips them, then
`SableCars.registerPayloads` crashes (`NoSuchMethodError … FuelSyncPayload.handle`). `Fix.java` (ASM) moves the
`@OnlyIn(CLIENT)` from each handler onto the lambdas inside it, so the handler exists on the server while the
client-only code (screens, sounds, client state) is still stripped there.

- Server only: run `apply.sh <server-dir>` after packwiz installs mods. Players keep the original jar.
- The mod is All Rights Reserved: the patched jar is never committed or shipped; only this patch tool is.
- Reported upstream (CurseForge project 1547642). Drop this once the author ships a fix; re-check on every Sable Cars update.
- Verified 2026-12-09: the harness server boots with it. Not yet tested: driving cars with a client on a dedicated server.

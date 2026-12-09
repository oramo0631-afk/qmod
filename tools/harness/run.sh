#!/usr/bin/env bash
# Qmod progression check: boot the pack headless, dump final recipes/tags, compute reachability.
# Usage: tools/harness/run.sh <workdir>   (needs Java 21, ~6 GB RAM, internet to Mojang/NeoForge/Modrinth/CurseForge CDN)
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"; W="${1:-$REPO/.harness}"; mkdir -p "$W"; cd "$W"
NF=$(grep -E '^neoforge' "$REPO/pack.toml" | cut -d'"' -f2)
[ -f run.sh ] || { curl -sL -o nf.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NF/neoforge-$NF-installer.jar"; java -jar nf.jar --installServer . >/dev/null; }
[ -f packwiz-installer.jar ] || curl -sL -o packwiz-installer.jar https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar
[ -f packwiz-installer-bootstrap.jar ] || curl -sL -o packwiz-installer-bootstrap.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
java -jar packwiz-installer-bootstrap.jar --bootstrap-no-update -g -s server "file://$REPO/pack.toml"
# Known server-incompatible mods (crash a dedicated server): set aside for the check
mkdir -p disabled; for m in sablecars; do mv mods/*$m* disabled/ 2>/dev/null || true; done
cp "$REPO/tools/harness/zz_qmod_dump.js" kubejs/server_scripts/
echo eula=true > eula.txt; printf 'online-mode=false\nview-distance=3\nsimulation-distance=3\nlevel-name=harness\nmax-tick-time=-1\n' > server.properties
echo "-Xms4G -Xmx4G" > user_jvm_args.txt; rm -rf harness kubejs/exports
bash run.sh nogui > boot.log 2>&1 || true
grep -E "qmod-dump" boot.log || { grep -E "Failure message|Exception message" boot.log | head; exit 1; }
python3 "$REPO/tools/harness/reach.py" "$W" "$REPO/tools/harness/last-report.md"

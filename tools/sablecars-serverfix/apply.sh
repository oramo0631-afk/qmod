#!/usr/bin/env bash
# Server-only fix for Sable Cars 1.5.0 crashing a dedicated server (NoSuchMethodError on payload handlers).
# Patches the jar in a server's mods/ folder in place. Clients keep the original jar from CurseForge.
# Usage: tools/sablecars-serverfix/apply.sh <server-dir>   (needs Java 21 + internet to Maven Central for ASM)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; S="$1"; W="$(mktemp -d)"
JAR=$(ls "$S"/mods/sablecars-*.jar | grep -v serverfix | head -1)
for a in asm asm-tree; do curl -sL -o "$W/$a.jar" "https://repo1.maven.org/maven2/org/ow2/asm/$a/9.7.1/$a-9.7.1.jar"; done
CP="$W/asm.jar:$W/asm-tree.jar"; mkdir -p "$W/bin" "$W/x"
javac -cp "$CP" -d "$W/bin" "$HERE/Fix.java"
(cd "$W/x" && unzip -q "$JAR")
java -cp "$CP:$W/bin" Fix $(grep -l -r "net/neoforged/api/distmarker/OnlyIn" "$W/x/com/sappyeddie/sablecars/network")
OUT="${JAR%.jar}-serverfix.jar"; (cd "$W/x" && zip -q -r -X "$OUT" .)
mkdir -p "$S/disabled" && mv "$JAR" "$S/disabled/"
echo "patched -> $OUT"; rm -rf "$W"

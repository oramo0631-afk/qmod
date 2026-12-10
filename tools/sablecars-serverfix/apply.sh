#!/usr/bin/env bash
# Server-only fix for Sable Cars 1.5.0 crashing a dedicated server (NoSuchMethodError on payload handlers).
# Patches the jar in a server's mods/ folder in place. Clients keep the original jar from CurseForge.
# Usage: tools/sablecars-serverfix/apply.sh <server-dir>   (needs Java 21 + internet to Maven Central for ASM)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; S="$1"; W="$(mktemp -d)"
JAR=$(ls "$S"/mods/sablecars-*.jar | grep -v serverfix | head -1)
# ASM: download (retry + zip check), else fall back to the copy NeoForge installed into the server's libraries/
for a in asm asm-tree; do
  ok=; for i in 1 2 3; do curl -sL -o "$W/$a.jar" "https://repo1.maven.org/maven2/org/ow2/asm/$a/9.7.1/$a-9.7.1.jar" && unzip -tq "$W/$a.jar" >/dev/null 2>&1 && { ok=1; break; }; sleep 2; done
  if [ -z "$ok" ]; then f=$(ls -1 "$S"/libraries/org/ow2/asm/$a/*/$a-*.jar 2>/dev/null | sort -V | tail -1); [ -n "$f" ] && cp "$f" "$W/$a.jar" || { echo "no usable $a.jar"; exit 1; }; fi
done
CP="$W/asm.jar:$W/asm-tree.jar"; mkdir -p "$W/bin" "$W/x"
javac -cp "$CP" -d "$W/bin" "$HERE/Fix.java"
(cd "$W/x" && unzip -q "$JAR")
java -cp "$CP:$W/bin" Fix $(grep -l -r "net/neoforged/api/distmarker/OnlyIn" "$W/x/com/sappyeddie/sablecars/network")
OUT="${JAR%.jar}-serverfix.jar"; (cd "$W/x" && zip -q -r -X "$OUT" .)
mkdir -p "$S/disabled" && mv "$JAR" "$S/disabled/"
echo "patched -> $OUT"; rm -rf "$W"

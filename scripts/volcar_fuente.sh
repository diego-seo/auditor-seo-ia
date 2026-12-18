#!/usr/bin/env bash
# Uso: bash scripts/volcar_fuente.sh <fuente s1x> <archivo de salida>
# Recupera entera una respuesta que el plugin context-mode indexó y recortó.
# Solo hace falta si tienes instalado ese plugin.
F=$(ls -d "$HOME"/.claude/plugins/cache/context-mode/context-mode/*/search.mjs 2>/dev/null | sort -V | tail -1)
[ -z "$F" ] && { echo "No se encontró el plugin context-mode." >&2; exit 1; }
R="$(cd "$(dirname "$0")/.." && pwd)"
P="$(cd "$R" && pwd -W 2>/dev/null)"; [ -z "$P" ] && P="$R"
off=0; : > "$2"
while :; do
  out=$(node "$F" "$1" '' "$P" "$off")
  case "$out" in "No more text"*) break;; esac
  hdr=$(printf '%s\n' "$out" | head -1)
  end=$(printf '%s' "$hdr" | sed -E 's/.*bytes [0-9]+-([0-9]+) of ([0-9]+).*/\1/')
  tot=$(printf '%s' "$hdr" | sed -E 's/.*bytes [0-9]+-([0-9]+) of ([0-9]+).*/\2/')
  printf '%s\n' "$out" | sed '1d' | sed '/^More: /d' >> "$2"
  case "$end$tot" in *[!0-9]*|"") echo "Respuesta inesperada: $hdr" >&2; exit 1;; esac
  [ "$end" -ge "$tot" ] && break
  off=$end
done

#!/usr/bin/env bash
#
# ПОРЯДОК РЕЛИЗА (важно для CI): CI адаптеров сверяет пины в README ядра с
# версией pi-адаптера в ЭТОМ репозитории. Сначала пушьте пины в core-web-search,
# ЗАТЕМ мержите адаптер — иначе шаг «Check core README pins» ловит гонку
# (ядро ещё не догнало версию) и падает. Перезапуск — любой коммит в master.
#
# Update the adapter version pins in the core repo READMEs
# (core-web-search/README.md, README.en.md): every
# `agents-web-search.git@vX.Y.Z` becomes `@v<current>`.
#
# Run from the agents-web-search repo root after a version bump:
#   scripts/update-core-readme-pins.sh [path-to-core-repo]
# CI check (no writes; exits 1 when pins are stale):
#   scripts/update-core-readme-pins.sh --check [path-to-core-repo]
#
# The core repo must have a clean README working tree (the script commits
# nothing; review and commit the diff yourself).
set -euo pipefail

CHECK=0
if [ "${1:-}" = "--check" ]; then
  CHECK=1
  shift
fi

cd "$(dirname "$0")/.."

VERSION="$(node -p "require('./packages/pi/package.json').version")"
CORE_DIR="${1:-../core-web-search}"
[ -d "$CORE_DIR" ] || { echo "core repo not found: $CORE_DIR" >&2; exit 1; }

STALE=0
for file in "$CORE_DIR/README.md" "$CORE_DIR/README.en.md"; do
  [ -f "$file" ] || continue
  if grep -q "agents-web-search.git@v${VERSION}" "$file"; then
    [ "$CHECK" = 1 ] && echo "pins ok at v${VERSION}: $file"
    continue
  fi
  if [ "$CHECK" = 1 ]; then
    echo "STALE pins (expected v${VERSION}): $file" >&2
    STALE=1
  else
    # Only the install-command pins (agents-web-search.git@vX.Y.Z) are touched.
    # Без `sed -i`: BSD sed съедает -E как аргумент -i, regex уходит в BRE и
    # ссылка на группу ломается — на macOS режим записи не работал вообще.
    tmp="$file.pins-tmp"
    sed -E "s/(agents-web-search\\.git@)v[0-9]+\\.[0-9]+\\.[0-9]+/\\1v${VERSION}/g" "$file" > "$tmp"
    mv "$tmp" "$file"
    echo "pins updated to v${VERSION}: $file"
  fi
done

if [ "$STALE" = 1 ]; then
  echo "run: scripts/update-core-readme-pins.sh $CORE_DIR" >&2
  exit 1
fi

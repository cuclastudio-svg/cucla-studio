#!/usr/bin/env bash
# Cài môi trường dựng Cục Lạ một lệnh (Codex, máy cá nhân, GitHub). Phiên bản ghim lấy từ produce.yml.
set -e
cd "$(dirname "$0")/../../.."
# Install into the same directory that preflight/produce actually use.
export CUCLA_FONTS="$PWD/fonts/STAGWARH_Fonts"
# Unit tests run from studio/v8 and also import repository-root packages.
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
if [ -n "${GITHUB_ENV:-}" ]; then
  printf 'CUCLA_FONTS=%s\nPYTHONPATH=%s\n' "$CUCLA_FONTS" "$PYTHONPATH" >> "$GITHUB_ENV"
fi
if ! command -v ffmpeg >/dev/null || ! ldconfig -p 2>/dev/null | grep -q libcairo.so.2; then
  (sudo apt-get update -qq && sudo apt-get install -y ffmpeg libcairo2) || apt-get install -y ffmpeg libcairo2 || echo "Cảnh báo: chưa cài được ffmpeg/libcairo2"
fi
PINS=$(grep -o 'pip install numpy==[^#]*' .github/workflows/produce.yml | head -1 | sed 's/pip install //')
python -m pip install $PINS 2>/dev/null || python -m pip install --break-system-packages $PINS
python studio/v8/tools/setup_fonts.py studio/v8/assets/type38.zip
echo "export CUCLA_FONTS=$PWD/fonts/STAGWARH_Fonts"
test -s "$CUCLA_FONTS/MaisonNeueExtended-Black.otf"
echo "export PYTHONPATH=$PWD"
echo "Môi trường sẵn sàng. Chạy: PYTHONPATH=$PWD CUCLA_FONTS=$PWD/fonts/STAGWARH_Fonts python studio/v8/tools/preflight.py episodes/<slug>/story.json"

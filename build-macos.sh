#!/usr/bin/env bash
# Build the Mac app and a drag-to-Applications .dmg.
# Usage: ./build-macos.sh 1.1.31 [path/to/dataverse_config.json]
set -euo pipefail
VERSION="${1:?version required, e.g. 1.1.31}"
DV_CONFIG="${2:-}"
ARCH="$(uname -m)"   # arm64 (Apple Silicon) or x86_64 (Intel)
cd "$(dirname "$0")"

mkdir -p build/release-config
cat > build/release-config/update_config.json <<JSON
{"version": "$VERSION", "source": "http",
 "url": "https://github.com/jmlinguito-ux/gdpt/releases/latest/download/", "prerelease": false}
JSON

# icon.icns from app-icon.png
ICONSET=build/icon.iconset
rm -rf "$ICONSET"; mkdir -p "$ICONSET"
for s in 16 32 128 256 512; do
  sips -z $s $s app-icon.png --out "$ICONSET/icon_${s}x${s}.png" >/dev/null
  d=$((s*2)); sips -z $d $d app-icon.png --out "$ICONSET/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$ICONSET" -o build/icon.icns

export GDPT_UPDATE_CONFIG="build/release-config/update_config.json"
export GDPT_VERSION="$VERSION"
if [ -n "$DV_CONFIG" ]; then export GDPT_DATAVERSE_CONFIG="$(cd "$(dirname "$DV_CONFIG")" && pwd)/$(basename "$DV_CONFIG")"; fi
python -m PyInstaller --clean --noconfirm Ground-Data-Processing-Tool.spec

APP="dist/Ground Data Processing Tool.app"
[ -d "$APP" ] || { echo "Missing $APP"; exit 1; }
# Ad-hoc signature so Apple Silicon will launch it (no paid Developer ID needed).
codesign --force --deep --sign - "$APP"

mkdir -p Releases build/dmg
rm -rf build/dmg/*; cp -R "$APP" build/dmg/; ln -s /Applications build/dmg/Applications
DMG="Releases/GroundDataProcessingTool-$VERSION-mac-$ARCH.dmg"
rm -f "$DMG"
# hdiutil sometimes fails with "Resource busy" on CI runners; retry a few times.
for attempt in 1 2 3 4 5; do
  if hdiutil create -volname "Ground Data Processing Tool" -srcfolder build/dmg -ov -format UDZO "$DMG"; then break; fi
  [ "$attempt" = 5 ] && exit 1
  echo "hdiutil failed (attempt $attempt); retrying..."; sleep $((attempt*5))
done
echo "Built $DMG"

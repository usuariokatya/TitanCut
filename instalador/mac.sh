#!/bin/bash
# Empaqueta TitanCut.app en un .dmg y lo prueba entero, tal como lo abriría una persona.
set -euo pipefail
aviso() { echo "::notice::$1"; }
A=dist/TitanCut.app; C=Contents/MacOS/TitanCut-cli; mkdir -p capturas; T=$(mktemp -d); export TITANCUT_DATOS="$T/datos"; mkdir -p "$TITANCUT_DATOS"
codesign --verify --deep --strict "$A" && aviso "firma local correcta"
mkdir "$T/dmg"; cp -R "$A" "$T/dmg/"; ln -s /Applications "$T/dmg/Applications"; cp LICENCIAS.md "$T/dmg/Licencias.txt"
hdiutil create -quiet -volname TitanCut -srcfolder "$T/dmg" -format UDZO dist/TitanCut-Mac.dmg
hdiutil attach -quiet -nobrowse -readonly -mountpoint "$T/m" dist/TitanCut-Mac.dmg; cp -R "$T/m/TitanCut.app" "$T/"; hdiutil detach -quiet "$T/m"; A="$T/TitanCut.app"
aviso "dmg de $(du -m dist/TitanCut-Mac.dmg | cut -f1) MB"

F=$("$A/$C" lista >/dev/null; find "$A" -name 'ffmpeg-mac*' -type f | head -1); echo '{"modelo":"tiny","idioma":""}' > "$TITANCUT_DATOS/config.json"
say -o "$T/v.aiff" "Hello and welcome to this new video. [[slnc 1500]] Today we are testing the editor. [[slnc 1500]] Thank you for watching."
"$F" -v error -f lavfi -i testsrc2=s=1280x720:r=30 -i "$T/v.aiff" -shortest -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac "$T/v.mp4"
"$A/$C" nuevo "$T/v.mp4" --nombre Mac | tee "$T/o.txt"; I=$(sed -n 's/^ID //p' "$T/o.txt"); aviso "transcrito: $(tail -3 "$T/o.txt" | tr '\n' ' ')"
V=$("$A/$C" version "$I" 9:16 | sed -n 's/^ID //p'); "$A/$C" exportar "$V"; S="$TITANCUT_DATOS/exportados"; ls "$S"
"$F" -hide_banner -i "$S"/*.mp4 2>&1 | grep -E 'Duration|Video' | cut -c1-150 | while read -r l; do aviso "short exportado: $l"; done || true
"$F" -v error -y -ss 1 -i "$S"/*.mp4 -frames:v 1 capturas/short.png
aviso "codificador: $(python -c 'from motor import medios; print(medios.codificador())')"

python pruebas/ventana.py capturas/editor.png | tee "$T/w.txt"; aviso "ventana: $(tail -1 "$T/w.txt")"
/usr/libexec/PlistBuddy -c "Print CFBundleExecutable" -c "Print LSBackgroundOnly" "$A/Contents/Info.plist" || true
t=0; open --env TITANCUT_DATOS="$TITANCUT_DATOS" "$A"
until curl -s -o /dev/null http://127.0.0.1:8719/ || [ $t -ge 60 ]; do sleep 2; t=$((t+2)); done; sleep 5
screencapture -x capturas/app.png || true; ps -axo pid,etime,command | grep '[T]itanCut.app' || echo "no hay proceso"; echo "registro:"; cat "$TITANCUT_DATOS/registro.txt" || true
[ $t -lt 60 ] || { echo "::error::la app no ha arrancado en 60 s"; exit 1; }
aviso "la app instalada se abre en ~$t s: $(osascript -e 'tell application "System Events" to get name of every process whose visible is true' 2>/dev/null || echo '?')"
pkill -f "TitanCut.app/Contents/MacOS/TitanCut" || true

#!/bin/bash
# (15/10) Espera a que termine la tanda en curso de bajar_originales.py y repite hasta 3 pasadas más para
# recuperar los videos que fallaron por cortes de internet (el script salta los que ya están).
# Mira el proceso de python (no yt-dlp: entre video y video hay una pausa sin yt-dlp y arrancaría de más).
cd "$(dirname "$0")/.."
corriendo() { powershell -NoProfile -Command "(Get-CimInstance Win32_Process | Where-Object { \$_.CommandLine -match 'bajar_originales.py' }).Count" | tr -d '\r'; }
while [ "$(corriendo)" != "0" ]; do sleep 60; done
for i in 1 2 3; do
  echo "== pasada extra $i $(date)" >> analisis/originales-bajada.out
  python conectores/bajar_originales.py >> analisis/originales-bajada.out 2>&1
done

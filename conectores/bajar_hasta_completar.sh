#!/bin/bash
# (15/10) Espera a que termine la tanda en curso y repite hasta 3 pasadas más para recuperar los videos
# que fallaron por cortes de internet (el script salta los que ya están).
cd "$(dirname "$0")/.."
while tasklist | grep -qi "yt-dlp"; do sleep 60; done
for i in 1 2 3; do
  echo "== pasada extra $i $(date)" >> analisis/originales-bajada.out
  python conectores/bajar_originales.py >> analisis/originales-bajada.out 2>&1
done

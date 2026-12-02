# Cuántos procesos de bajar_originales.py hay (lo usa bajar_hasta_completar.sh)
(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'bajar_originales\.py' }).Count

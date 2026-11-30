$env:REGION="us"; $env:NETWORK="network_us.pkl"; $env:NPROC="6"; $env:R_SHF="200"; $env:R_TAIL="50"
foreach ($y in 2025,2024) { $env:YEAR="$y"; python -u 04_run.py *> "..\..\results\core\us_$y.log" }

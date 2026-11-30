param([string]$Part, [int]$WaitPid = 0)
if ($WaitPid -gt 0) { while (Get-Process -Id $WaitPid -ErrorAction SilentlyContinue) { Start-Sleep 30 } }
if ($Part -eq "cnti") {
  $env:REGION="cn"; $env:NETWORK="network.pkl"; $env:NPROC="18"; $env:YEAR="2025"; $env:NYEARS="30"
  python -u 09_modelti.py *> "..\..\results\modelti\run_cn_2025.log"
}
if ($Part -eq "cnti2024") {
  $env:REGION="cn"; $env:NETWORK="network.pkl"; $env:NPROC="12"; $env:YEAR="2024"; $env:NYEARS="30"
  python -u 09_modelti.py *> "..\..\results\modelti\run_cn_2024.log"
}
if ($Part -eq "us") {
  $env:REGION="us"; $env:NETWORK="network_us.pkl"; $env:NPROC="10"; $env:NYEARS="100"
  foreach ($y in 2025,2024) { $env:YEAR="$y"; python -u 07_depmodels.py *> "..\..\results\depmodels\run_us_$y.log" }
}


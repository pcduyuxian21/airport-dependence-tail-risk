$env:NPROC="18"
foreach ($r in "cn","us") {
  $env:REGION=$r; if ($r -eq "us") { $env:NETWORK="network_us.pkl" } else { $env:NETWORK="network.pkl" }
  foreach ($y in 2025,2024) { $env:YEAR="$y"; $env:NYEARS="100"; python -u 07_depmodels.py *> "..\..\results\depmodels\run_${r}_$y.log" }
  foreach ($y in 2024,2025) { $env:YEAR="$y"; $env:NYEARS="30"; python -u 09_modelti.py *> "..\..\results\modelti\run_${r}_$y.log" }
}

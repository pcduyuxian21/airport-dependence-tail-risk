param([int]$WaitPid = 0)
if ($WaitPid -gt 0) { while (Get-Process -Id $WaitPid -ErrorAction SilentlyContinue) { Start-Sleep 30 } }
$env:REGION="cn"; $env:YEAR="2025"; $env:NPROC="6"; $env:R_SENS="20"; $env:STATES=""; $env:Z_STRESS="2"
$env:N_HUBS="12"; $env:LAMBDA_CARGO="10"
foreach ($r in 50,120,200) {
  $env:SUB_KM="$r"; $env:NETWORK="network_sub$r.pkl"; python -u 03_network.py *> "..\..\results\sens\build_sub$r.log"
}
$map = [ordered]@{ "r0"="network_sub0.pkl"; "r50"="network_sub50.pkl"; "r80"="network_sub80.pkl"; "r100"="network.pkl"; "r120"="network_sub120.pkl"; "r150"="network_sub150.pkl"; "r200"="network_sub200.pkl" }
foreach ($k in $map.Keys) { $env:NETWORK=$map[$k]; python -u 11_sens.py $k *>> ..\..\results\sens\run_radius.log }
$env:NETWORK="network.pkl"

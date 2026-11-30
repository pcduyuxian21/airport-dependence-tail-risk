$env:REGION="cn"; $env:YEAR="2025"; $env:NPROC="6"; $env:R_SENS="20"
$nets = @{ "sub0"=@{SUB_KM="0"}; "sub80"=@{SUB_KM="80"}; "sub150"=@{SUB_KM="150"}; "hubs8"=@{N_HUBS="8"}; "hubs16"=@{N_HUBS="16"}; "lam5"=@{LAMBDA_CARGO="5"}; "lam20"=@{LAMBDA_CARGO="20"} }
foreach ($k in $nets.Keys) {
  $env:SUB_KM="100"; $env:N_HUBS="12"; $env:LAMBDA_CARGO="10"
  foreach ($p in $nets[$k].Keys) { Set-Item "env:$p" $nets[$k][$p] }
  $env:NETWORK="network_$k.pkl"; python -u 03_network.py *> "..\..\results\sens\build_$k.log"
}
foreach ($z in "1.5","3") { $env:Z_STRESS=$z; python -u 02_states.py "states_z$z.parquet" *> "..\..\results\sens\states_z$z.log" }
$env:Z_STRESS="2"
$env:NETWORK="network.pkl"; $env:STATES=""; python -u 11_sens.py base *>> ..\..\results\sens\run.log
foreach ($k in $nets.Keys) { $env:NETWORK="network_$k.pkl"; python -u 11_sens.py $k *>> ..\..\results\sens\run.log }
$env:NETWORK="network.pkl"
foreach ($z in "1.5","3") { $env:STATES="states_z$z.parquet"; python -u 11_sens.py "z$z" *>> ..\..\results\sens\run.log }

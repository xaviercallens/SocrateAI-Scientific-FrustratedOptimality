# SIGMA-PC 1A, frozen under prereg/SIGMA-PC-1A. Mutant gate, then all strips (5 in parallel), then controls and the false arm.
[Threading.Thread]::CurrentThread.CurrentCulture = [Globalization.CultureInfo]::InvariantCulture
(Get-Process -Id $PID).PriorityClass = "BelowNormal"
$env:OPENBLAS_NUM_THREADS = "1"
$exe = "D:\xdev\optfrust-pb2b-run\rust-target\release\torus.exe"
$py = "D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe"
$C = "D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\E1A"
$W = "D:\xdev\optfrust-pb2b-run\pc1a"
New-Item -ItemType Directory -Force "$W\certs", "$C\verdicts" | Out-Null
& $py -I "$C\mutants_1a.py" $py "$W\dry\cert_nacl_2.2550.json"
if ($LASTEXITCODE -ne 0) { "MUTANT GATE FAILED: no strip run"; exit 2 }
$strips = @()
for ($k = 13; $k -ge 0; $k--) { $strips += ,@(("{0:F3}" -f (2.10 + 0.01 * $k)), ("{0:F3}" -f (2.11 + 0.01 * $k)), 20000000) }
for ($k = 9; $k -ge 0; $k--) { $strips += ,@(("{0:F3}" -f (2.050 + 0.005 * $k)), ("{0:F3}" -f (2.055 + 0.005 * $k)), 20000000) }
$strips += ,@("1.850", "1.860", 2000000)          # false arm
$one = {
  param($exe, $py, $C, $W, $s1, $s2, $cap)
  [Threading.Thread]::CurrentThread.CurrentCulture = [Globalization.CultureInfo]::InvariantCulture
  (Get-Process -Id $PID).PriorityClass = "BelowNormal"
  $env:OPENBLAS_NUM_THREADS = "1"
  $v = "$C\verdicts\nacl_${s1}_${s2}.txt"
  $mid = "{0:F4}" -f (([double]$s1 + [double]$s2) / 2)
  $pad = (& $py -I "$C\pad_for.py" $s1 $s2).Trim()
  $out = @("== nacl [$s1,$s2] search at $mid, pad $pad, cap $cap")
  $out += (& $exe nacl 13 20000 $mid $mid 0.1 $cap $pad "$W\certs" smooth o2)
  $f = "$W\certs\cert_nacl_$mid.json"
  if (Test-Path $f) {
    $out += ((Get-FileHash $f -Algorithm SHA256).Hash.ToLower() + "  cert_nacl_$mid.json")
    $out += (& $py -I "$C\check_cert_1a.py" nacl $f $s1 $s2 2>&1 | ForEach-Object { "$_" })
    $out += "rc=$LASTEXITCODE"
  } else { $out += "nacl [$s1,$s2] SEARCH UNDECIDED (no certificate)"; $out += "rc=search_undecided" }
  [IO.File]::WriteAllLines($v, $out)
}
$jobs = @()
foreach ($s in $strips) {
  while (@($jobs | Where-Object { $_.State -eq "Running" }).Count -ge 5) { Start-Sleep 5 }
  $j = Start-Job -ScriptBlock $one -ArgumentList $exe, $py, $C, $W, $s[0], $s[1], $s[2]
  $jobs += $j
}
$jobs | Wait-Job | Out-Null
$top = "$W\certs\cert_nacl_2.2350.json"
if (Test-Path $top) {
  foreach ($m in "--plant", "drop_leaf", "--sound") { & $py -I "$C\check_cert_1a.py" nacl $top 2.230 2.240 $m; "control $m rc=$LASTEXITCODE" }
} else { "controls not run: no certificate for the top strip" }
Get-ChildItem "$C\verdicts\*.txt" | ForEach-Object { $l = Get-Content $_; "$($_.BaseName): " + (($l | Select-String "certified=|UNDECIDED").Line -join " ") + " " + ($l | Select-Object -Last 1) }
"ALLDONE"

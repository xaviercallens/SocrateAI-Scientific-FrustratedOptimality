# SIGMA-PC 1A dry run, strip [2.250, 2.260] (outside the claim; already zero-free by F33). Run from anywhere.
$env:OPENBLAS_NUM_THREADS = "1"
$exe = "D:\xdev\optfrust-pb2b-run\rust-target\release\torus.exe"
$py = "D:\xdev\optfrust-pb2b-run\venv\Scripts\python.exe"
$C = "D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\E1A"
$dry = "D:\xdev\optfrust-pb2b-run\pc1a\dry"
New-Item -ItemType Directory -Force $dry | Out-Null
& $exe nacl 13 20000 2.255 2.255 0.1 20000000 0.06 $dry smooth o2
$f = "$dry\cert_nacl_2.2550.json"
(Get-FileHash $f -Algorithm SHA256).Hash.ToLower() + "  cert_nacl_2.2550.json"
& $py -I D:\xdev\optfrust-pb2b\repro\torus_partition_check.py --selftest; "partition selftest rc=$LASTEXITCODE"
$t0 = Get-Date
& $py -I "$C\check_cert_1a.py" nacl $f 2.250 2.260; "normal rc=$LASTEXITCODE ($(((Get-Date)-$t0).TotalSeconds) s)"
foreach ($m in "--plant", "drop_leaf", "--sound") { & $py -I "$C\check_cert_1a.py" nacl $f 2.250 2.260 $m; "control $m rc=$LASTEXITCODE" }
& $py -I "$C\mutants_1a.py" $py $f; "mutant gate rc=$LASTEXITCODE"
"DRYDONE"

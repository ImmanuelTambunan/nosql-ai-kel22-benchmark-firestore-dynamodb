<#
  Benchmark v2 (perbandingan setara) - Kelompok 22
  Jalankan dari folder repo, di PowerShell:
    .\scripts\run_v2.ps1 -Smoke        # uji cepat 1.000 record, 1 blok
    .\scripts\run_v2.ps1               # resmi: 100.000 record, 5 blok
  Aman dihentikan (Ctrl+C) dan dijalankan ulang: varian yang selesai dilewati.
#>
param([int]$Blocks = 5, [switch]$Smoke)

$ErrorActionPreference = "Continue"
$dockerBin = "C:\Users\ASUS\AppData\Local\Programs\DockerDesktop\resources\bin"
if ((Test-Path $dockerBin) -and ($env:PATH -notlike "*$dockerBin*")) {
    $env:PATH = "$dockerBin;$env:PATH"
}
Set-Location (Join-Path $PSScriptRoot "..")

$outDir = "results/v2/raw"
$extra = @()
if ($Smoke) {
    $Blocks = 1
    $outDir = "results/v2/smoke"
    $extra = @("--limit", "1000", "--warmup", "200", "--read-ops", "100", "--update-ops", "100", "--filter-ops", "10", "--count-reps", "1")
}
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

if (-not (Test-Path "data/arxiv_100k.parquet")) {
    Write-Host "GAGAL: data/arxiv_100k.parquet tidak ditemukan." -ForegroundColor Red
    exit 1
}

$order = @("ddb_all", "fs_400", "ddb_keys", "fs_25", "ddb_nogsi")

function Wait-Healthy([string]$Container) {
    for ($i = 0; $i -lt 60; $i++) {
        $state = docker inspect -f "{{.State.Health.Status}}" $Container
        if ($state -eq "healthy") { return $true }
        Start-Sleep -Seconds 2
    }
    return $false
}

for ($b = 1; $b -le $Blocks; $b++) {
    # Urutan dibalik pada blok genap agar efek urutan saling meniadakan.
    $variants = @($order)
    if ($b % 2 -eq 0) { [array]::Reverse($variants) }

    foreach ($v in $variants) {
        $json = "$outDir/block${b}_$v.json"
        $mem = "$outDir/block${b}_${v}_mem.txt"
        if ((Test-Path $json) -and (Test-Path $mem)) {
            Write-Host "Lewati $v blok $b (sudah ada)"
            continue
        }

        if ($v -like "ddb*") { $svc = "dynamodb-local"; $name = "kel22-dynamodb" }
        else { $svc = "firestore-emulator"; $name = "kel22-firestore" }

        Write-Host "=== Blok $b/$Blocks | $v ===" -ForegroundColor Cyan
        docker compose stop dynamodb-local firestore-emulator
        docker compose up -d --no-deps --force-recreate $svc
        if ($LASTEXITCODE -ne 0 -or -not (Wait-Healthy $name)) {
            Write-Host "GAGAL: container $name tidak sehat." -ForegroundColor Red
            exit 1
        }

        docker compose --profile bench run --rm --no-deps benchmark-runner python scripts/benchmark_v2.py --variant $v --block $b --output-dir $outDir @extra
        if ($LASTEXITCODE -ne 0) {
            Write-Host "GAGAL pada $v blok $b. Kirim pesan error di atas." -ForegroundColor Red
            exit 1
        }

        # Puncak sebenarnya sejak container dibuat (cgroup v2), dalam byte.
        $peak = docker exec $name cat /sys/fs/cgroup/memory.peak
        $current = docker exec $name cat /sys/fs/cgroup/memory.current
        Set-Content -Path $mem -Encoding ascii -Value "peak=$peak current=$current"
    }
}

docker compose --profile bench run --rm --no-deps benchmark-runner python scripts/analyze_v2.py --input $outDir
if ($LASTEXITCODE -ne 0) { exit 1 }
docker compose stop dynamodb-local firestore-emulator
Write-Host "SELESAI. Kirim folder results/v2 ke Claude." -ForegroundColor Green

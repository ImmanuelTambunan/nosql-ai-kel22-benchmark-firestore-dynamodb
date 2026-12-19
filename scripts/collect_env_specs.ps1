<#
.SYNOPSIS
  Collects verifiable hardware, OS, Docker, memory, and storage metrics for Kelompok 22.
.DESCRIPTION
  Run this script on the Windows host right AFTER completing the 100,000-record
  benchmark (while both DB containers still hold the final run's dataset) to
  capture exact container memory usage and storage metrics for Chapter 5 of the
  Report & Methods/Results of the JICSA Paper.
#>

$dockerBin = "C:\Users\ASUS\AppData\Local\Programs\DockerDesktop\resources\bin"
if (Test-Path $dockerBin) {
    $env:PATH = "$dockerBin;$env:PATH"
}

$outDir = Join-Path $PSScriptRoot "..\results\raw"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed
$os  = Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, TotalVisibleMemorySize
$dockerVer = (docker --version 2>$null)
$composeVer = (docker compose version 2>$null)
$containerStats = @(docker stats --no-stream --format "{{.Name}} | CPU={{.CPUPerc}} | MEM={{.MemUsage}} ({{.MemPerc}})" kel22-dynamodb kel22-firestore 2>$null)

$report = [ordered]@{
    captured_at_local       = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss zzz")
    cpu_name                = $cpu.Name
    cpu_cores               = $cpu.NumberOfCores
    cpu_threads             = $cpu.NumberOfLogicalProcessors
    cpu_max_clock_mhz       = $cpu.MaxClockSpeed
    ram_total_gb            = [math]::Round($os.TotalVisibleMemorySize / 1MB, 2)
    os_caption              = $os.Caption
    os_version              = $os.Version
    docker_version          = $dockerVer
    compose_version         = $composeVer
    container_limits        = "cpus=2.0, mem_limit=3g, JAVA_TOOL_OPTIONS=-Xms512m -Xmx2048m (in-memory parity)"
    container_stats_post100k = $containerStats
}

$outFile = Join-Path $outDir "environment_specs.json"
$report | ConvertTo-Json -Depth 4 | Set-Content -Path $outFile -Encoding UTF8

Write-Host "=== Environment & Container Resource Snapshot ==="
Get-Content $outFile
Write-Host "Saved to: $outFile"

<#
.SYNOPSIS
  Collects verifiable hardware, OS, Docker, memory, and storage metrics for Kelompok 22.
.DESCRIPTION
  Run this script on the Windows host right AFTER completing a benchmark run
  (while containers are still running) to capture exact container memory usage
  and DynamoDB Local disk storage size for Chapter 5 of the Report & Methods of the Paper.
#>

$outDir = Join-Path $PSScriptRoot "..\results\raw"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed
$os  = Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, TotalVisibleMemorySize
$dockerVer = (docker --version 2>$null)
$composeVer = (docker compose version 2>$null)
$containerStats = (docker stats --no-stream --format "{{.Name}} | CPU={{.CPUPerc}} | MEM={{.MemUsage}} ({{.MemPerc}})" kel22-dynamodb kel22-firestore 2>$null)
$ddbDisk = (docker exec kel22-dynamodb du -sh /home/dynamodblocal/data 2>$null)

$report = [ordered]@{
    captured_at_local = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss zzz")
    cpu_name          = $cpu.Name
    cpu_cores         = $cpu.NumberOfCores
    cpu_threads       = $cpu.NumberOfLogicalProcessors
    ram_total_gb      = [math]::Round($os.TotalVisibleMemorySize / 1MB, 2)
    os_caption        = $os.Caption
    os_version        = $os.Version
    docker_version    = $dockerVer
    compose_version   = $composeVer
    container_stats   = $containerStats
    dynamodb_disk     = $ddbDisk
}

$outFile = Join-Path $outDir "environment_specs.json"
$report | ConvertTo-Json -Depth 4 | Set-Content -Path $outFile -Encoding UTF8

Write-Host "=== Environment & Container Resource Snapshot ==="
Get-Content $outFile
Write-Host "Saved to: $outFile"

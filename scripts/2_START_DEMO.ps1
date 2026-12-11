# Lance tout ExamGuard IoT :
#   0. broker MQTT local si MQTT_HOST=localhost (HiveMQ Docker, sinon broker Python)
#   1. Subscriber  (MQTT -> SQLite)
#   2. Web         (site http://127.0.0.1:8080 : vidéo en direct + alertes)
#   3. Détecteur   (webcam + YOLO -> alertes MQTT + captures + flux vidéo :8081)
# Usage :
#   powershell -ExecutionPolicy Bypass -File scripts\2_START_DEMO.ps1 [-Camera 1] [-Source C:\chemin\photo.jpg]
param([int]$Camera = 0, [string]$Source)
$root = (Join-Path $PSScriptRoot '..' | Resolve-Path).Path
$py = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $py)) { Write-Host 'Lance d''abord scripts\1_INSTALL.ps1' -ForegroundColor Red; exit 1 }
if (-not (Test-Path (Join-Path $root '.env'))) { Copy-Item (Join-Path $root '.env.example') (Join-Path $root '.env') }

$mqttHost = (Select-String -Path (Join-Path $root '.env') -Pattern '^\s*MQTT_HOST\s*=\s*(.*)$').Matches.Groups[1].Value.Trim()
function Test-Broker {
    try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('127.0.0.1', 1883); $c.Close(); $true } catch { $false }
}

function Start-Part($title, $script) {
    Start-Process powershell -WorkingDirectory $root -ArgumentList '-NoExit', '-Command', "`$host.UI.RawUI.WindowTitle='$title'; & '$py' $script"
}

if ($mqttHost -in @('localhost', '127.0.0.1', '')) {
    if (Test-Broker) {
        Write-Host 'Broker MQTT déjà actif sur le port 1883.' -ForegroundColor Cyan
    } else {
        $dockerOk = $false
        if (Get-Command docker -ErrorAction SilentlyContinue) {
            docker info *> $null
            $dockerOk = ($LASTEXITCODE -eq 0)
        }
        if ($dockerOk) {
            Write-Host 'Broker : HiveMQ CE (Docker)' -ForegroundColor Cyan
            docker container inspect hivemq-ce *> $null
            if ($LASTEXITCODE -eq 0) { docker start hivemq-ce | Out-Null }
            else { docker run -d --name hivemq-ce -p 1883:1883 hivemq/hivemq-ce | Out-Null }
        } else {
            Write-Host 'Docker non démarré : broker Python (amqtt) à la place' -ForegroundColor Cyan
            Start-Part 'ExamGuard - Broker MQTT' 'broker\local_broker.py'
        }
        for ($i = 0; $i -lt 40 -and -not (Test-Broker); $i++) { Start-Sleep -Seconds 1 }
        if (-not (Test-Broker)) { Write-Host 'Le broker ne répond pas sur 1883.' -ForegroundColor Red; exit 1 }
    }
}

Start-Part 'ExamGuard - Subscriber' 'monitoring\subscriber.py'
Start-Sleep -Seconds 2
Start-Part 'ExamGuard - Web' 'monitoring\web_dashboard.py'
Start-Sleep -Seconds 2

if ($Source) { $detArgs = "--source '$((Resolve-Path $Source).Path)'" } else { $detArgs = "--camera $Camera" }
Start-Part 'ExamGuard - Detecteur' "detector\forbidden_detection.py $detArgs"
Start-Sleep -Seconds 4
Start-Process 'http://127.0.0.1:8080'

Write-Host 'Ouvre http://127.0.0.1:8080 — Ctrl+C dans la fenêtre Détecteur pour arrêter' -ForegroundColor Green

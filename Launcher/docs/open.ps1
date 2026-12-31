# สิ่งที่ shortcut เรียก: ให้แน่ใจว่า launcher รันอยู่ แล้วเปิดเบราว์เซอร์
# พอร์ตมาจาก .env ที่เดียว - ห้ามเขียน literal ที่นี่
$ErrorActionPreference = 'Stop'
$proj = Split-Path $PSScriptRoot -Parent
$envFile = Join-Path $proj '.env'
$port = (Select-String -Path $envFile -Pattern '^\s*LAUNCHER_PORT\s*=\s*(\d+)').Matches[0].Groups[1].Value
if (-not $port) { throw "LAUNCHER_PORT not found in $envFile" }

if (-not (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)) {
    & (Join-Path $PSScriptRoot 'start.ps1') | Out-Null
    # รอจนพอร์ตขึ้น (สูงสุด ~15 วิ) ค่อยเปิดเบราว์เซอร์ ไม่งั้นเจอ ERR_CONNECTION_REFUSED
    for ($i = 0; $i -lt 60; $i++) {
        if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) { break }
        Start-Sleep -Milliseconds 250
    }
}

Start-Process "http://127.0.0.1:$port"

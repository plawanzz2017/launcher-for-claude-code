# wtgrid — เปิด Windows Terminal ทีเดียวหลาย pane, 1 pane ต่อ project (สูงสุด 8) ไม่มี control pane
# เลือก/เพิ่ม/เอาออกประจำวันทำที่ Launcher (ติ๊กการ์ด → ปุ่ม wtgrid) ซึ่งเรียก wtgrid-apply.ps1
# สคริปต์นี้คือทางเข้าจาก command line:
#
#   wtgrid webterm deploy app-c      # ชื่อโฟลเดอร์ใต้ D:\Projects (ชั้น 1 หรือ 2) หรือ path เต็ม
#   wtgrid webterm deploy:pwsh       # กำหนด agent เฉพาะ pane
#   wtgrid -Agent pwsh a b c d      # เปลี่ยน default ทุก pane
#   wtgrid -DryRun webterm deploy    # พิมพ์ argv ของ wt เฉย ๆ ไม่เปิดหน้าต่าง
#   wtgrid -Windowed a b            # ไม่เต็มจอ (ปกติเปิดเต็มจอ)
#   wtgrid -Restore                 # เปิดกริดชุดล่าสุดที่บันทึกไว้ claude ต่อ session เดิม (--continue)
#
# นิยาม agent อ่านจาก config\agents.json (ตั้ง WTGRID_CONFIG ถ้าย้ายที่). เปิดหน้าต่างใหม่เสมอ

[CmdletBinding()]
param(
  [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
  [string[]]$Projects,
  [string]$Agent = 'claude',
  [switch]$DryRun,
  [switch]$Windowed,   # ปกติเปิดเต็มจอ — กริดในหน้าต่างเล็กอ่านไม่ออก
  [switch]$Restore
)
$ErrorActionPreference = 'Stop'

. (Join-Path $PSScriptRoot 'wtgrid-lib.ps1')

try {
  $cfg = Get-WtConfig

  if (-not $Restore -and (-not $Projects -or $Projects.Count -eq 0)) {
    Write-Host "wtgrid <project> [<project> ...]   — 1 pane ต่อ project, สูงสุด $($script:WtMaxPanes) pane" -ForegroundColor Cyan
    Write-Host '  ต่อ pane: <project>:<agent>   ทุก pane: -Agent <agent>   ดูเฉย ๆ: -DryRun   ไม่เต็มจอ: -Windowed   ชุดล่าสุด: -Restore'
    Write-Host ('  agent: ' + ($cfg.AgentIds -join ' · ') + "   (default $Agent)") -ForegroundColor DarkGray
    Write-Host '  เลือกด้วยการติ๊กการ์ดใน Launcher ได้เช่นกัน' -ForegroundColor DarkGray
    exit 0
  }

  # foreach ไม่ใช่ pipeline: $null | ForEach-Object {} รันหนึ่งรอบด้วย $_=$null
  $panes = @()
  if ($Restore) {
    $state = Get-WtGridState
    if (-not $state -or @($state.panes).Count -eq 0) { Die 'ไม่มี saved state ให้ restore' }
    foreach ($sp in $state.panes) {
      if (-not $sp.dir) { continue }   # state รุ่นเก่า (id จาก projects.json) ไม่มี dir
      try { $panes += Resolve-Pane "$($sp.dir):$($sp.agent)" $cfg $Agent -Resume }
      catch { Write-Host "! ข้าม $($sp.dir): $($_.Exception.Message)" -ForegroundColor Yellow }
    }
    if ($panes.Count -eq 0) { Die 'restore ไม่สำเร็จ (โฟลเดอร์ที่บันทึกไว้หายไปหมด)' }
  }
  foreach ($t in $Projects) { $panes += Resolve-Pane $t $cfg $Agent }

  $null = Open-WtGrid $panes -Windowed:$Windowed -DryRun:$DryRun
}
catch {
  Write-Host "! $($_.Exception.Message)" -ForegroundColor Red
  exit 1
}

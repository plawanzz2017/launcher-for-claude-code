# wtgrid-pane.ps1 — bootstrap ของแต่ละ pane: เขียน session marker แล้วรัน agent
# เรียกผ่าน wtgrid-lib.ps1::Get-PaneCommand เท่านั้น (pwsh -NoExit -NoLogo -File ... -Agent -Dir -Label)
# agent จบ (/exit) → pane กลายเป็น "ช่องว่าง" (<pid>.vacant) รอ wtgrid-apply.ps1 ส่งโปรแกรมถัดไปมาเปิดในที่เดิม
# (<pid>.next) — ไม่งั้น pane ค้างเป็น shell เปล่าที่ wtgrid มองไม่เห็น โปรแกรมใหม่ไปแตก pane อื่น หรือ exit หมด
# แล้วไปเปิดหน้าต่างใหม่ทั้งที่หน้าต่างเดิมยังอยู่ (ผู้ใช้ขอ 2026-10-04) · Enter ในช่องว่าง = ใช้ shell นี้ต่อตามเดิม
[CmdletBinding()]
param(
  [Parameter(Mandatory)][string]$Agent,
  [Parameter(Mandatory)][string]$Dir,
  [Parameter(Mandatory)][string]$Label,
  [switch]$Resume
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'wtgrid-lib.ps1')

$markerDir = Join-Path $env:TEMP 'wtgrid'
New-Item -ItemType Directory -Force -Path $markerDir | Out-Null
$markerPath = Join-Path $markerDir "$PID.json"
$vacantPath = Join-Path $markerDir "$PID.vacant"
$nextPath = Join-Path $markerDir "$PID.next"

# เก็บ pid ไว้ในตัว marker เอง: ปิด pane ด้วยกากบาทจน finally ไม่ทำงาน Get-WtSessions
# ก็ยังเช็คได้ว่า pid ตายแล้วและกวาดทิ้งเอง
# procStart = StartTime ของ process จริง (ไม่ใช่เวลาที่เขียนไฟล์) — Windows หมุน pid กลับมาใช้ซ้ำ
# ภายในวันเดียว marker ค้างจึงกลายเป็น session ผีของ process คนอื่นที่บังเอิญได้ pid เดิม
# (เจอจริง 2026-08-29: pid ของ pane เมื่อวานกลายเป็น extension-host กับ OpenConsole วันนี้
# console เห็น 2 session ที่ไม่มีอยู่ restore เลยบอกว่า "เปิดอยู่แล้ว" ทั้งที่จอว่างเปล่า)
# Get-WtSessions เทียบค่านี้กับ StartTime ปัจจุบัน — ต่างเมื่อไหร่คือ pid ซ้ำ ไม่ใช่ pane ของเรา
$procStart = (Get-Process -Id $PID).StartTime.ToString('o')
$procName = (Get-Process -Id $PID).ProcessName
function Write-PaneMarker([string]$path, $cur) {
  [pscustomobject]@{
    pid       = $PID
    label     = $cur.Label
    dir       = $cur.Dir
    agent     = $cur.Agent
    started   = (Get-Date).ToString('o')
    procStart = $procStart
    procName  = $procName
  } | ConvertTo-Json | Set-Content -Path $path -Encoding UTF8
}

# Status รวมบน control pane: statusline.ps1 (~\.claude) เขียน snapshot ต่อ session เฉพาะเมื่อเห็น env
# สองตัวนี้ (statusline.ps1:237-239) — ใช้ contract เดิมของ WebTerm ทั้งดุ้น จะได้ไม่ต้องแตะไฟล์นั้น
# ซึ่ง Claude spawn ใหม่ทุกครั้งที่วาดแถบ ในทุก pane ที่รันอยู่พร้อมกัน (แก้พลาด = แถบหายทั้งจอทันที)
# คนละโฟลเดอร์กับ WebTerm เพื่อไม่ให้ id ชนกัน (ที่นี่ session = $PID ตรงกับ pid ในไฟล์ marker
# ข้างบน — wtgrid-console.ps1 จึงจับ snapshot เข้ากับ session ได้โดยไม่ต้องมี id แยกอีกชุด)
# ผลข้างเคียงที่ตั้งใจ: pane เลิกวาด CPU/RAM กับแถบ limit ของตัวเอง ($inWebTerm) ค่าพวกนั้นเหมือนกัน
# ทุก pane อยู่แล้ว ย้ายไปโผล่ครั้งเดียวบน control pane
$env:WEBTERM_SESSION = "$PID"
$env:WEBTERM_STATUS_DIR = Join-Path $env:TEMP 'claude\wtgrid-status'

# กัน transcript saving โดน suppress: pane นี้เป็น session หลักของจริง ไม่ใช่ child session
# แม้จะ inherit CLAUDE_CODE_CHILD_SESSION มาจาก process แม่ที่ spawn wtgrid ก็ตาม
# ล้าง env ของ Bash tool ใน Claude ที่ติดมาเมื่อ Launcher ถูก (re)start จากในเซสชัน Claude —
# NO_COLOR=1 ทำให้ทุก pane ขาวดำ, GIT_TERMINAL_PROMPT=0 ทำให้ git ถามรหัสไม่ได้ (เจอจริง 2026-09-29)
Get-ChildItem Env: | Where-Object {
  $_.Name -match '^(CLAUDECODE|CLAUDE_CODE_.*|CLAUDE_PID|AI_AGENT|NO_COLOR|GIT_ASKPASS|GIT_EDITOR|GIT_TERMINAL_PROMPT|GCM_INTERACTIVE)$'
} | ForEach-Object { Remove-Item "Env:\$($_.Name)" -ErrorAction SilentlyContinue }

function Invoke-PaneAgent($cur) {
  Set-Location -Path $cur.Dir
  $cfg = Get-WtConfig
  $a = $cfg.AgentCfg.($cur.Agent)
  if (-not $a) {
    Write-Host "! ไม่รู้จัก agent '$($cur.Agent)' ใน agents.json" -ForegroundColor Red
    return
  }
  $agentArgs = @($a.args)
  $iCmd = [array]::IndexOf($agentArgs, '-Command')
  $iFile = [array]::IndexOf($agentArgs, '-File')
  if ($iCmd -ge 0 -and ($iCmd + 1) -lt $agentArgs.Count) {
    $cmdStr = $agentArgs[$iCmd + 1]
    $hasTranscript = ($a.PSObject.Properties.Name -contains 'transcript') -and $a.transcript
    # -Resume: ต่อ --continue เฉพาะ agent ที่ transcript:true ใน agents.json (ตอนนี้มีแค่ claude)
    # และเฉพาะ dir ที่เคยมี session จริง — โปรเจกต์ที่พึ่ง add ใหม่ยังไม่มีโฟลเดอร์ใน ~\.claude\projects
    # --continue จะพัง "No conversation found to continue" แล้วโยนกลับมาที่ shell เปล่า (เจอจริง 2026-09-08)
    if ($cur.Resume -and $hasTranscript) {
      $sanitized = ($cur.Dir -replace '[:\\/]', '-')
      $sessionDir = Join-Path $env:USERPROFILE ".claude\projects\$sanitized"
      if (Test-Path $sessionDir) {
        $cmdStr = "$cmdStr --continue"
      }
    }
    # สีพื้นหลัง pane ตามสถานะ (แดงเกือบดำ = กำลังทำงาน, เขียวเกือบดำ = autohandoff run ของ $Dir
    # ยังวิ่ง, เหลืองเกือบดำ = shell เบื้องหลังยังไม่จบ, ปกติ = ว่าง) เฉพาะ agent ที่มี transcript จริง (claude) — ดู Start-WtPaneColorWatcher ใน
    # wtgrid-lib.ps1 สำหรับ heuristic ทั้งชุด ต้องปิด watcher ทุกครั้งที่ claude จบ ไม่งั้น pane
    # ค้างสีสุดท้ายไว้ตอนกลับมาที่ prompt เปล่าของ pwsh -NoExit
    $colorJob = if ($hasTranscript) { Start-WtPaneColorWatcher $PID $env:WEBTERM_STATUS_DIR $Dir } else { $null }
    try { Invoke-Expression $cmdStr }
    finally { Stop-WtPaneColorWatcher $colorJob $PID }
  }
  elseif ($iFile -ge 0 -and ($iFile + 1) -lt $agentArgs.Count) {
    & $agentArgs[$iFile + 1]
  }
  # ไม่มีทั้งคู่ (เช่น agent 'pwsh') → เหลือ shell เปล่า ปล่อยผ่านไป -NoExit ข้างนอกจัดการ
}

# รอโปรแกรมถัดไป — คืนค่า pane ใหม่ หรือ $null ถ้าผู้ใช้กด Enter (ใช้ shell นี้ต่อ)
function Wait-PaneFill($last) {
  Write-PaneMarker $vacantPath $last
  Write-Host ''
  Write-Host '○ ช่องว่าง — ติ๊กโปรแกรมใน Launcher เพื่อเปิดที่นี่ · Enter = ใช้ shell นี้ต่อ' -ForegroundColor DarkGray
  try {
    while ($true) {
      if (Test-Path $nextPath) {
        $n = $null
        try { $n = Get-Content $nextPath -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
        Remove-Item $nextPath -Force -ErrorAction SilentlyContinue
        if ($n -and $n.dir) {
          try { Clear-Host } catch {}
          return [pscustomobject]@{ Agent = [string]$n.agent; Dir = [string]$n.dir; Label = [string]$n.label; Resume = [bool]$n.resume }
        }
      }
      # stdin ถูก redirect (เทส) = KeyAvailable ขว้าง — รอไฟล์อย่างเดียว
      try { if ([Console]::KeyAvailable -and [Console]::ReadKey($true).Key -eq 'Enter') { return $null } } catch {}
      Start-Sleep -Milliseconds 300
    }
  }
  finally { Remove-Item $vacantPath -Force -ErrorAction SilentlyContinue }
}

$cur = [pscustomobject]@{ Agent = $Agent; Dir = $Dir; Label = $Label; Resume = [bool]$Resume }
try {
  while ($cur) {
    Write-PaneMarker $markerPath $cur
    try { Invoke-PaneAgent $cur }
    catch { Write-Host "! $($_.Exception.Message)" -ForegroundColor Red }
    finally { Remove-Item -Path $markerPath -Force -ErrorAction SilentlyContinue }
    $cur = Wait-PaneFill $cur
  }
}
finally {
  Remove-Item -Path $markerPath, $vacantPath, (Join-Path $markerDir "$PID.cleared"), (Join-Path $markerDir "$PID.busy") -Force -ErrorAction SilentlyContinue
}

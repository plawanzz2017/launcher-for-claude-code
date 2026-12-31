# wtgrid-bar.ps1 — แถบสถานะเต็มความกว้างใต้กริด: CPU · RAM · limit 5h/wk รวมครั้งเดียว (Open-WtGrid วางให้)
#   -Window <ชื่อ>   ชื่อหน้าต่าง WT ของกริดนี้ — state ชี้หน้าต่างอื่นแล้ว (rebuild) = แถบนี้ออกเอง
# ไม่เขียน marker ใน %TEMP%\wtgrid จึงไม่ถูกนับเป็น session ของกริด
# ออกเอง → profile "wtgrid" (closeOnExit: always) ปิด pane → pane สุดท้ายของหน้าต่าง = หน้าต่างปิดตาม
[CmdletBinding()]
param([string]$Window = '')
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'wtgrid-lib.ps1')

$pollMs = 60000       # ทั้ง loop ทุก 1 นาที (ผู้ใช้สั่ง 2026-12-04) — ขนาด pane เปลี่ยน/กริดปิด ช้าได้ถึง 1 นาทีเช่นกัน
$graceSec = 60        # pane ยังเขียน marker ไม่ทัน/state ยังไม่บันทึก — ห้ามตัดสินว่า "กริดว่าง" ก่อนนี้
$started = Get-Date
$seenOwn = $false     # state เคยชี้หน้าต่างนี้แล้ว — หลังจากนั้นชี้ที่อื่น = ถูก rebuild ไปแล้ว
$emptyRounds = 0
$lastW = -1; $lastH = -1
$fresh = @()
$e = [char]27

try { [Console]::CursorVisible = $false } catch {}
# console เปิดมาด้วย OEM codepage — ไม่ตั้ง ข้อความไทยในแถบกลายเป็น ???
try { [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false) } catch {}
try { $Host.UI.RawUI.WindowTitle = 'wtgrid' } catch {}

while ($true) {
  try {
    $sessions = @(Get-WtSessions)
    $state = Get-WtGridState
    $own = $Window -and $state -and ([string]$state.window -eq $Window)
    if ($own) { $seenOwn = $true }
    if ($seenOwn -and -not $own) { break }
    $pastGrace = ((Get-Date) - $started).TotalSeconds -gt $graceSec
    # ช่องว่าง (pane ที่ /exit รอโปรแกรมถัดไป) ยังนับเป็นกริดที่มีชีวิต — แถบหายไปจะทำให้ช่องขยายผิดรูป
    if ($sessions.Count -eq 0 -and @(Get-WtVacant).Count -eq 0) { $emptyRounds++ } else { $emptyRounds = 0 }
    if ($pastGrace -and $emptyRounds -ge 2) { break }

    $w = 120; $h = 1
    try { $w = [Console]::WindowWidth - 1; $h = [Console]::WindowHeight } catch {}
    $sys = Get-WtSysStatus
    # limit ล่าสุดของบัญชีอาจอยู่ใน pane หน้าต่างอื่น — อ่านไฟล์สดทุกรอบ
    $fresh = @(Get-WtFreshSnapshots)
    $roll = Get-WtRollup (Get-WtSnapshots $sessions) $fresh
    $line = Format-WtBarLine $sys $roll $sessions.Count $w
    # pane สูง ~3 แถว (ขั้นต่ำของ WT) — วางข้อความแถวกลาง
    $row = if ($h -ge 3) { 2 } else { 1 }
    # ล้างทุกแถวทุกรอบ ไม่ใช่แค่แถวที่เขียน: pane เปลี่ยนสูง (เพิ่ม/ปิด pane) แถวที่วางข้อความย้าย + WT reflow
    # ข้อความเดิม — บรรทัดเก่าค้างกลายเป็นแถบสองแถว (ผู้ใช้แจ้ง 2026-10-22) · ขนาดเปลี่ยน = ล้าง scrollback ด้วย
    $frame = [System.Text.StringBuilder]::new()
    if ($w -ne $lastW -or $h -ne $lastH) { $null = $frame.Append("$e[3J"); $lastW = $w; $lastH = $h }
    for ($r = 1; $r -le [math]::Max($h, 1); $r++) {
      $null = $frame.Append("$e[$r;1H$e[2K")
      if ($r -eq $row) { $null = $frame.Append($line) }
    }
    [Console]::Out.Write($frame.ToString())
  }
  catch {
    try { [Console]::Out.Write("$e[H$e[2K! $($_.Exception.Message)") } catch {}
  }
  Start-Sleep -Milliseconds $pollMs
}

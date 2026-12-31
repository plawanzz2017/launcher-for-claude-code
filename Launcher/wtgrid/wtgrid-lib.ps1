# wtgrid-lib.ps1 — โค้ดร่วมของ wtgrid.ps1 / wtgrid-apply.ps1 / wtgrid-pane.ps1 (dot-source เท่านั้น)
# รายชื่อโปรเจกต์เป็นของ Launcher (การ์ด) — wtgrid ไม่มีทะเบียนของตัวเองแล้ว รับ path ของโฟลเดอร์ตรง ๆ
$ErrorActionPreference = 'Stop'
$script:WtGridRoot = $PSScriptRoot
$script:WtMaxPanes = 8
# ชื่อสั้นบน command line (wtgrid deploy) หาโฟลเดอร์ใต้ root นี้ ชั้น 1 ก่อนแล้วชั้น 2
$script:WtCfg = Join-Path $PSScriptRoot '..\launcher.config.json'
$script:WtRoots = @(if (Test-Path $script:WtCfg) { (Get-Content -Raw -Encoding UTF8 $script:WtCfg | ConvertFrom-Json).roots | Where-Object { $_.on } | ForEach-Object { $_.path } })

function Say($msg, $color = 'Cyan') { Write-Host "> $msg" -ForegroundColor $color }
# Die ขว้าง exception แทนการ exit ตรง ๆ — ใช้ร่วมกับ console/pane ที่ต้อง catch แล้วทำงานต่อได้
# ผู้เรียกที่อยากได้พฤติกรรมเดิม (พิมพ์ "! msg" สีแดงแล้ว exit 1) ต้องครอบ try/catch เอง
function Die($msg) { throw $msg }

function Get-WtConfig {
  $cfgDir = if ($env:WTGRID_CONFIG) { $env:WTGRID_CONFIG } else { Join-Path $PSScriptRoot 'config' }
  $agentPath = Join-Path $cfgDir 'agents.json'
  if (-not (Test-Path $agentPath)) { Die "ไม่เจอ $agentPath — ตั้ง WTGRID_CONFIG ให้ชี้ไปโฟลเดอร์ config ของ wtgrid" }
  $agentCfg = Get-Content $agentPath -Raw -Encoding UTF8 | ConvertFrom-Json
  [pscustomobject]@{
    AgentPath = $agentPath
    AgentCfg  = $agentCfg
    AgentIds  = @($agentCfg.PSObject.Properties.Name)
  }
}

# คืน argv ที่ให้ wt: เรียก wtgrid-pane.ps1 เสมอ — ทุกอย่างเป็น -File + named parameter
# (ไม่มี -Command ที่ต้องแหวกเครื่องหมายคำพูดข้าม parser ของ wt กับของ pwsh พร้อมกัน)
function Get-PaneCommand($project, [string]$agentId, [switch]$Resume) {
  $paneScript = Join-Path $script:WtGridRoot 'wtgrid-pane.ps1'
  $argv = @(
    'pwsh.exe', '-NoExit', '-NoLogo', '-File', $paneScript,
    '-Agent', $agentId, '-Dir', $project.Dir, '-Label', $project.Label
  )
  if ($Resume) { $argv += '-Resume' }
  $argv
}

# เติม --title/-d/cmd ของ pane หนึ่งตัวต่อท้าย argv ที่กำลังประกอบอยู่ — ใช้ profile "wtgrid"
# (closeOnExit: always ใน Windows Terminal settings.json) เสมอ เพราะเราปิด pane ด้วย
# Stop-Process -Force เป็นหลัก ซึ่งไม่ผ่านเงื่อนไข exit code 0 ของ closeOnExit แบบ default
# ("graceful") — ไม่ตั้ง profile นี้ pane ที่ถูกฆ่าจะค้างเป็น "process exited" ไม่ปิดเอง
function Add-PaneArgs($argvList, $pane) {
  $argvList.Add('--title'); $argvList.Add($pane.Label)
  $argvList.Add('--suppressApplicationTitle')
  $argvList.Add('--profile'); $argvList.Add('wtgrid')
  $argvList.Add('-d'); $argvList.Add($pane.Dir)
  foreach ($t in $pane.Cmd) { $argvList.Add([string]$t) }
}

# ';' คั่นคำสั่งของ wt — แต่ห้ามนำหน้า *คำสั่งแรก* ของ argv: wt อ่าน "คำสั่งว่างก่อน ;" เป็น new-tab
# เสมอ argv แบบ '-w <ชื่อ> ; sp ...' จึงเปิดแท็บใหม่แล้วไป split ในแท็บนั้น ไม่ใช่ split แท็บที่เปิดอยู่
# (เจอจริง 2026-08-29: restore เข้าหน้าต่างเดิมได้ถูกตัว แต่ session ทั้งชุดไปโผล่แท็บที่ 2
#  control pane เลยเหลือกินพื้นที่คนเดียวทั้งแท็บแรก) — เส้นทางที่ขึ้นต้นด้วย 'nt' (wtgrid.ps1)
# ไม่เคยเจอเพราะมีคำสั่งจริงนำอยู่แล้ว
function Add-WtSep($argvList) {
  $hasCmd = $false
  # เช็คบนสำเนา ไม่วนบน list ที่กำลังจะ Add เข้าไป (mutate ระหว่าง foreach = enumerator พัง)
  foreach ($t in @($argvList)) {
    if ($t -in @(';', 'nt', 'new-tab', 'sp', 'split-pane', 'mf', 'move-focus')){ $hasCmd = $true; break }
  }
  if ($hasCmd) { $argvList.Add(';') }
}

# เปิดกริดเป็นหลายคำสั่ง wt ไม่ใช่ argv ก้อนเดียว: คำสั่งแรก 'nt' เปิดหน้าต่าง (pane แรก) ที่เหลือคำสั่งละหนึ่ง
# split เข้าหน้าต่างชื่อนั้น โดยเดินโฟกัส 'mf first' + nextInOrder ตามโครง tree (แบบเดียวกับ Get-WtAddArgv)
# ก้อนเดียวพังมาแล้วทุกวิธีย้ายโฟกัส เพราะ wt รันคำสั่งเร็วกว่าที่หน้าต่าง/pane ใหม่จะนิ่ง:
#   'mf left' อิงตำแหน่งบนจอที่ยังไม่นิ่ง (2026-09-29: 2+2+1 → 1+1+3)
#   'mf previousInOrder' เดินจาก pane ผิดตัว เพราะโฟกัสไป pane ใหม่ช้า (2026-10-03: 2+2+2 → 2+1+3)
#   'fp -t <id>' id เลื่อนเมื่อแถบล่างถูกปฏิเสธ (หน้าต่าง -M ยังไม่ขยายตอน split แถบ จึงเตี้ยเกิน) + โฟกัสช้า
#     ทับ fp (2026-10-04: 2+2+2+1 → 3+1+1+2 ไม่มีแถบ)
# in-order ไม่ขึ้นกับแถบ: แถบเป็น leaf ท้ายสุดของ tree เสมอ จะถูกปฏิเสธหรือไม่ ลำดับ pane กริดก็เท่าเดิม
# คืน {Calls = argv ต่อคำสั่ง wt, Tree = โครงที่ได้ (บันทึกลง state)}
function Get-WtOpenCalls($panes, [string]$winName, [switch]$Windowed, $barFraction = $null) {
  $panes = @($panes)
  $rowsPer = Get-RowsPerColumn $panes.Count
  $cols = $rowsPer.Count
  $grid = @()
  $i = 0
  foreach ($r in $rowsPer) { $grid += , @($panes[$i..($i + $r - 1)]); $i += $r }

  $calls = [System.Collections.Generic.List[object]]::new()
  $first = [System.Collections.Generic.List[string]]::new()
  $first.Add('-w'); $first.Add($winName)
  if (-not $Windowed) { $first.Add('-M') }
  $first.Add('nt')
  Add-PaneArgs $first $grid[0][0]
  $calls.Add($first)
  $tree = New-WtLeaf $grid[0][0].Dir

  if ($null -ne $barFraction) {
    # หน้าต่างยังมี pane เดียว 'sp -H' จึงได้แถบเต็มความกว้าง ส่วนที่เหลือแตกเฉพาะส่วนบน
    $calls.Add((Get-WtBarCall $winName $barFraction))
    $tree = New-WtSplit 'H' ([double]$barFraction) $tree (New-WtLeaf '' $true)
  }

  # คอลัมน์ต่อกันไปทางขวา แล้วแถว — [ผ่า pane ไหน, ทิศ, ส่วนของ pane ใหม่, pane ใหม่]
  $splits = @()
  for ($c = 1; $c -lt $cols; $c++) {
    $splits += , @($grid[$c - 1][0], 'V', ([double]($cols - $c) / ($cols - $c + 1)), $grid[$c][0])
  }
  for ($c = 0; $c -lt $cols; $c++) {
    $n = $rowsPer[$c]
    for ($r = 1; $r -lt $n; $r++) {
      $splits += , @($grid[$c][$r - 1], 'H', ([double]($n - $r) / ($n - $r + 1)), $grid[$c][$r])
    }
  }
  foreach ($s in $splits) {
    $rects = @(Get-WtRects $tree)
    $idx = -1
    for ($k = 0; $k -lt $rects.Count; $k++) {
      if (-not $rects[$k].leaf.bar -and (Get-WtKey $rects[$k].leaf.dir) -eq (Get-WtKey $s[0].Dir)) { $idx = $k; break }
    }
    $plan = [pscustomobject]@{ index = $idx; leaf = $rects[$idx].leaf; d = $s[1]; f = $s[2] }
    $calls.Add((Get-WtAddArgv $winName $plan $s[3]))
    $tree = Split-WtLeaf $tree $plan.leaf $plan.d $plan.f (New-WtLeaf $s[3].Dir)
  }
  [pscustomobject]@{ Calls = $calls; Tree = $tree }
}

# --- แถบสถานะล่างกริด (wtgrid-bar.ps1) ---------------------------------------------
# WT ไม่ยอม split ถ้า pane ใหม่เตี้ยกว่า ~70px — ปฏิเสธเงียบ ๆ ไม่มี error แถบแค่ไม่โผล่ (วัดจริง
# 2026-09-29 บนจอ 1200px: --size 0.06 ไม่ได้, 0.07 ได้ ≈ 3 แถว) สัดส่วนตายตัวจึงใช้ไม่ได้ทุกจอ —
# คิดจากความสูงพื้นที่ทำงานของจอหลัก (หน้าต่าง -M) ให้ได้ ~82px ไม่ว่าจอไหน
$script:WtBarPx = 82
function Get-WtBarFraction {
  $h = 0
  try {
    Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
    $h = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Height - 32   # หัก tab bar ของ WT
  }
  catch {}
  if ($h -le 0) { return 0.08 }
  [math]::Min(0.2, [math]::Max(0.05, $script:WtBarPx / $h))
}

function Get-WtBarCall([string]$winName, [double]$fraction) {
  $st = [System.Collections.Generic.List[string]]::new()
  $st.Add('-w'); $st.Add($winName)
  $st.Add('sp'); $st.Add('-H')
  Add-Size $st $fraction
  $st.Add('--title'); $st.Add('wtgrid')
  $st.Add('--suppressApplicationTitle')
  $st.Add('--profile'); $st.Add('wtgrid')
  $st.Add('-d'); $st.Add($script:WtGridRoot)
  foreach ($t in @('pwsh.exe', '-NoLogo', '-NoProfile', '-File', (Join-Path $script:WtGridRoot 'wtgrid-bar.ps1'), '-Window', $winName)) { $st.Add($t) }
  , $st
}

# รอระหว่างคำสั่ง wt: หลัง 'nt' ให้หน้าต่างเปิดและขยายเต็มจอก่อน (แถบที่ split ตอนหน้าต่างยังเล็กจะเตี้ยเกิน
# ถูกปฏิเสธ) หลัง split ให้โฟกัสไป pane ใหม่ให้เสร็จก่อนคำสั่งถัดไปเดินโฟกัส
$script:WtOpenSettleMs = 1500
$script:WtSplitSettleMs = 450

# เปิดหน้าต่าง WT ใหม่ทั้งกริด (Get-WtOpenCalls) แล้วบันทึก state (รวมชื่อหน้าต่าง) — คืนชื่อหน้าต่าง
# ชื่อ unique ต่อรอบ ไม่ใช่ '-w 0'/'-1': ทุกคำสั่งหลัง 'nt' และ wtgrid-apply.ps1 ต้องยิง 'wt -w <ชื่อนี้>'
# กลับเข้าหน้าต่างเดิม ('-w 0' ชี้หน้าต่างผิดเมื่อมี WT อื่นเปิดอยู่ก่อน — เจอจริง 2026-08-26)
# -DryRun: พิมพ์ argv แล้วคืน $null ไม่เปิดอะไร ไม่แตะ state
function Open-WtGrid($panes, [switch]$Windowed, [switch]$DryRun, [switch]$NoBar) {
  $panes = @($panes)
  if ($panes.Count -eq 0) { Die 'ไม่มี project ให้เปิด' }
  if ($panes.Count -gt $script:WtMaxPanes) { Die "$($panes.Count) pane มากเกินไป — สูงสุด $($script:WtMaxPanes)" }
  $winName = "wtgrid-$PID-$(Get-Random -Maximum 999999)"
  $bar = if ($NoBar) { $null } else { Get-WtBarFraction }
  $open = Get-WtOpenCalls $panes $winName -Windowed:$Windowed $bar
  $shape = (Get-RowsPerColumn $panes.Count) -join '+'
  $plan = ($panes | ForEach-Object { "$($_.Label)[$($_.Agent)]" }) -join '  '
  if ($DryRun) {
    Say "$($panes.Count) pane · $shape"
    Write-Host "  $plan" -ForegroundColor DarkGray
    foreach ($call in $open.Calls) {
      Write-Host 'wt ' -NoNewline -ForegroundColor DarkGray
      foreach ($t in $call) {
        if ($t -eq ';') { Write-Host '; ' -NoNewline -ForegroundColor DarkGray }
        elseif ($t -match '\s') { Write-Host "`"$t`" " -NoNewline }
        else { Write-Host "$t " -NoNewline }
      }
      Write-Host ''
    }
    return $null
  }
  $wt = Get-Command wt.exe -ErrorAction SilentlyContinue
  if (-not $wt) { Die 'ไม่เจอ wt.exe บน PATH — ติดตั้ง Windows Terminal จาก Microsoft Store' }
  Say "$($panes.Count) pane · $shape · $plan"
  $i = 0
  foreach ($call in $open.Calls) {
    if ($i -gt 0) { Start-Sleep -Milliseconds $(if ($i -eq 1) { $script:WtOpenSettleMs } else { $script:WtSplitSettleMs }) }
    & $wt.Source @call
    $i++
  }
  Save-WtGridState $panes $winName $true $open.Tree
  $winName
}

# ฆ่า pane เดียวแบบไม่แตะตัวอื่น — ไม่เรียก wt เลย เพราะ profile "wtgrid" (closeOnExit: always,
# Add-PaneArgs ด้านบน) ทำให้ WT ปิด pane เองและจัดพื้นที่ที่เหลือใหม่ให้อัตโนมัติเมื่อ process tree ตาย
function Remove-PaneSurgical($session) {
  # เช็คตัวตนซ้ำก่อนยิง: pid ที่ตายไปแล้วอาจถูก process อื่นสวมทับระหว่างที่เราถือ marker อยู่ —
  # taskkill /T /F ผิดตัวหมายถึงฆ่า process ของคนอื่นทั้ง tree (เกือบโดน extension-host มาแล้ว)
  if (Test-WtMarkerAlive $session) {
    # /T ฆ่าทั้ง process tree — เหตุผลเดียวกับใน Rebuild-ProjectGrid (กัน claude.exe ลอยเป็น orphan)
    try { & taskkill.exe /PID $session.pid /T /F 2>$null | Out-Null } catch {}
  }
  $dir = Join-Path $env:TEMP 'wtgrid'
  Remove-Item (Join-Path $dir "$($session.pid).json"), (Join-Path $dir "$($session.pid).vacant") -Force -ErrorAction SilentlyContinue
}

# --- ช่องว่าง: pane ที่ agent จบแล้ว (/exit) รอรับโปรแกรมถัดไปในที่เดิม (wtgrid-pane.ps1::Wait-PaneFill)
# <pid>.vacant ไม่ใช่ .json — Get-WtSessions และ launcher.py grid_sessions (glob *.json) จึงไม่นับเป็น pane ที่เปิดอยู่
function Get-WtVacant {
  $dir = Join-Path $env:TEMP 'wtgrid'
  if (-not (Test-Path $dir)) { return @() }
  $out = @()
  Get-ChildItem $dir -Filter '*.vacant' -ErrorAction SilentlyContinue | ForEach-Object {
    $m = $null
    try { $m = Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
    if (-not $m -or -not $m.pid -or -not (Test-WtMarkerAlive $m)) { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue; return }
    $out += $m
  }
  return $out
}

# สั่งช่องว่างเปิด $pane (ผลของ Resolve-Pane) — เขียนไฟล์ชั่วคราวแล้ว rename ให้ pane ไม่อ่านเจอครึ่งไฟล์
function Send-WtVacantFill($slot, $pane, [bool]$Resume = $false) {
  $dir = Join-Path $env:TEMP 'wtgrid'
  $tmp = Join-Path $dir "$($slot.pid).next.tmp"
  [pscustomobject]@{ dir = $pane.Dir; label = $pane.Label; agent = $pane.Agent; resume = $Resume } |
    ConvertTo-Json | Set-Content -Path $tmp -Encoding UTF8
  Move-Item -LiteralPath $tmp -Destination (Join-Path $dir "$($slot.pid).next") -Force
}

# --- โครงกริดใน state: เพิ่ม/ปิด pane โดยไม่แตะ pane อื่นเลย (ผู้ใช้ยืนยัน 2026-10-01: ห้าม restart pane ที่ทำงานอยู่)
# WT ไม่มีคำสั่ง resize/ย้าย pane จาก command line — rebuild เป็นทางเดียวที่จะได้รูปมาตรฐานคืน และมันฆ่าทุก pane
# จึงเลิก rebuild อัตโนมัติ: จำ tree ของ WT ไว้ใน state (split เหมือน WT ทุกประการ: 'sp' แทน leaf ด้วย Split(d, เดิม, ใหม่, f)
# โดย f = ส่วนของ pane ใหม่, ปิด pane = พี่น้องขึ้นมาแทนที่ parent ทั้งก้อน) แล้วต่อ pane ใหม่ด้วยการผ่า pane ที่ใหญ่สุด
# รูปอาจไม่เท่ากันเป๊ะ ผู้ใช้กด "จัดใหม่" เองตอนว่างเพื่อกลับเป็นรูปมาตรฐาน
# leaf = {dir, bar} · split = {d: 'V'|'H', f, a, b} · ลำดับ in-order = ลำดับที่ 'mf first' + nextInOrder เดิน
$script:WtMinColWidth = 0.249   # คอลัมน์แคบสุด = 1/4 ของจอ (เท่ากริด 4 คอลัมน์) — แคบกว่านี้ผ่าแนวนอนแทน

function Get-WtKey([string]$d) { $d.TrimEnd('\').ToLowerInvariant() }
function New-WtLeaf([string]$dir, [bool]$bar = $false) { [pscustomobject]@{ dir = $dir; bar = $bar } }
function New-WtSplit([string]$d, [double]$f, $a, $b) { [pscustomobject]@{ d = $d; f = $f; a = $a; b = $b } }
function Test-WtSplit($n) { $null -ne $n.PSObject.Properties['d'] }

# Split ต่อกันทางขวาแบบที่ Get-WtOpenCalls สร้าง: [x0 | [x1 | [x2 ...]]] ขนาดเท่ากัน
function New-WtChain([string]$d, $nodes) {
  $nodes = @($nodes)
  if ($nodes.Count -eq 1) { return $nodes[0] }
  $rest = New-WtChain $d @($nodes[1..($nodes.Count - 1)])
  New-WtSplit $d (($nodes.Count - 1) / $nodes.Count) $nodes[0] $rest
}

# tree ของกริดมาตรฐาน (ตรงกับที่ Open-WtGrid เปิด) — $barFraction $null = ไม่มีแถบล่าง
function New-WtGridTree($dirs, $barFraction) {
  $dirs = @($dirs)
  $cols = [System.Collections.Generic.List[object]]::new()
  $i = 0
  foreach ($r in (Get-RowsPerColumn $dirs.Count)) {
    $cols.Add((New-WtChain 'H' @(for ($k = 0; $k -lt $r; $k++) { New-WtLeaf $dirs[$i + $k] })))
    $i += $r
  }
  $grid = New-WtChain 'V' $cols
  if ($null -eq $barFraction) { return $grid }
  New-WtSplit 'H' ([double]$barFraction) $grid (New-WtLeaf '' $true)
}

# leaf ทุกตัวตามลำดับ in-order พร้อมกรอบ (สัดส่วนของหน้าต่าง) — แถบล่างรวมอยู่ด้วย (bar = $true)
function Get-WtRects($tree) {
  $acc = [System.Collections.Generic.List[object]]::new()
  Add-WtRects $tree 0 0 1 1 $acc
  $acc.ToArray()   # ไม่ใช้ comma: ผู้เรียกห่อ @() เอง (comma + @() = array ที่มี List อยู่ตัวเดียว)
}

function Add-WtRects($n, [double]$x, [double]$y, [double]$w, [double]$h, $acc) {
  if (Test-WtSplit $n) {
    $f = [double]$n.f
    if ($n.d -eq 'V') {
      Add-WtRects $n.a $x $y ($w * (1 - $f)) $h $acc
      Add-WtRects $n.b ($x + $w * (1 - $f)) $y ($w * $f) $h $acc
    }
    else {
      Add-WtRects $n.a $x $y $w ($h * (1 - $f)) $acc
      Add-WtRects $n.b $x ($y + $h * (1 - $f)) $w ($h * $f) $acc
    }
  }
  else { $acc.Add([pscustomobject]@{ leaf = $n; x = $x; y = $y; w = $w; h = $h }) }
}

function Get-WtTreeDirs($tree) {
  if ($null -eq $tree) { return @() }
  @((Get-WtRects $tree) | Where-Object { -not $_.leaf.bar } | ForEach-Object { [string]$_.leaf.dir })
}

# ปิด pane ของ $dir: พี่น้องขึ้นมาแทน parent (WT ทำแบบเดียวกันเมื่อ process ของ pane ตาย) — คืน $null ถ้าไม่เหลืออะไร
function Remove-WtLeaf($n, [string]$dir) {
  if ($null -eq $n) { return $null }
  if (Test-WtSplit $n) {
    $a = Remove-WtLeaf $n.a $dir
    $b = Remove-WtLeaf $n.b $dir
    if ($null -eq $a) { return $b }
    if ($null -eq $b) { return $a }
    return New-WtSplit $n.d $n.f $a $b
  }
  if (-not $n.bar -and (Get-WtKey $n.dir) -eq (Get-WtKey $dir)) { return $null }
  $n
}

function Split-WtLeaf($n, $target, [string]$d, [double]$f, $newLeaf) {
  if ([object]::ReferenceEquals($n, $target)) { return New-WtSplit $d $f $n $newLeaf }
  if (Test-WtSplit $n) {
    return New-WtSplit $n.d $n.f (Split-WtLeaf $n.a $target $d $f $newLeaf) (Split-WtLeaf $n.b $target $d $f $newLeaf)
  }
  $n
}

# เปลี่ยนโปรแกรมของ leaf ตัวแรกที่ dir ตรง — โครง (และกรอบบนจอ) เหมือนเดิมทุกอย่าง (ช่องว่างรับโปรแกรมใหม่)
function Set-WtLeafDir($tree, [string]$oldDir, [string]$newDir) {
  $hit = @(Get-WtRects $tree) | Where-Object { -not $_.leaf.bar -and (Get-WtKey $_.leaf.dir) -eq (Get-WtKey $oldDir) } | Select-Object -First 1
  if (-not $hit) { return $tree }
  Copy-WtReplace $tree $hit.leaf (New-WtLeaf $newDir)
}

function Copy-WtReplace($n, $target, $newLeaf) {
  if ([object]::ReferenceEquals($n, $target)) { return $newLeaf }
  if (Test-WtSplit $n) {
    return New-WtSplit $n.d $n.f (Copy-WtReplace $n.a $target $newLeaf) (Copy-WtReplace $n.b $target $newLeaf)
  }
  $n
}

# wtgrid-apply.ps1 ตัดสินใจตรงนี้ (เทสได้โดยไม่เรียก wt): $sessions = pane ที่รันโปรแกรมอยู่, $vacant = ช่องว่าง,
# $want = dir ที่ติ๊ก. คืน {Tree, ToRemove (session), Fills ([slot, dir]), Adds (dir), NewWindow}
# ช่องว่างถูกเติมก่อนแตก pane ใหม่: dir เดิมของช่องก่อน (ติ๊กตัวที่เพิ่ง exit กลับมา = ลงที่เดิม) แล้วตามลำดับใน tree
# NewWindow เฉพาะเมื่อไม่มีทั้ง pane และช่องว่าง — exit หมดแล้วติ๊กใหม่ = ลงหน้าต่างเดิม
function Get-WtApplyPlan($tree, $sessions, $vacant, $want, $holes = @()) {
  $sessions = @($sessions); $vacant = @($vacant); $want = @($want)
  $holes = [System.Collections.Generic.List[object]]::new([object[]]@($holes | Where-Object { $_ }))
  $openKeys = @($sessions | ForEach-Object { Get-WtKey $_.dir })
  $vacKeys = @($vacant | ForEach-Object { Get-WtKey $_.dir })
  $wantKeys = @($want | ForEach-Object { Get-WtKey $_ })
  $toAdd = @($want | Where-Object { $openKeys -notcontains (Get-WtKey $_) })
  if ($sessions.Count -eq 0 -and $vacant.Count -eq 0) {
    return [pscustomobject]@{ Tree = $null; ToRemove = @(); Fills = @(); Adds = $toAdd; NewWindow = $true }
  }
  # โครงตอนนี้: ตัด leaf ที่ไม่ใช่ทั้ง pane และช่องว่าง (ปิดมือ) — มี pane ที่ไม่รู้จัก → เดากริดมาตรฐานจากของที่มี
  if ($tree) {
    foreach ($d in (Get-WtTreeDirs $tree)) {
      $k = Get-WtKey $d
      if ($openKeys -notcontains $k -and $vacKeys -notcontains $k) {
        $h = Get-WtLeafRect $tree $d
        if ($h) { $holes.Add($h) }
        $tree = Remove-WtLeaf $tree $d
      }
    }
    if ($tree) {
      $known = @(Get-WtTreeDirs $tree | ForEach-Object { Get-WtKey $_ })
      if (@($openKeys + $vacKeys | Where-Object { $known -notcontains $_ }).Count -gt 0) { $tree = $null }
    }
  }
  # เดากริดใหม่ = ไม่รู้ว่ารูเดิมอยู่ตรงไหนแล้ว
  if (-not $tree) { $holes.Clear(); $tree = New-WtGridTree @(@($sessions | ForEach-Object { $_.dir }) + @($vacant | ForEach-Object { $_.dir })) (Get-WtBarFraction) }

  $toRemove = @($sessions | Where-Object { $wantKeys -notcontains (Get-WtKey $_.dir) })
  foreach ($s in $toRemove) {
    $h = Get-WtLeafRect $tree $s.dir
    if ($h) { $holes.Add($h) }
    $tree = Remove-WtLeaf $tree $s.dir
  }

  $order = @(Get-WtTreeDirs $tree | ForEach-Object { Get-WtKey $_ })
  $slots = [System.Collections.Generic.List[object]]::new()
  foreach ($v in @($vacant | Sort-Object { $i = [array]::IndexOf($order, (Get-WtKey $_.dir)); if ($i -lt 0) { 999 } else { $i } })) { $slots.Add($v) }
  $fills = @(); $adds = @()
  $pending = [System.Collections.Generic.List[string]]::new()
  foreach ($d in $toAdd) {
    $same = $slots | Where-Object { (Get-WtKey $_.dir) -eq (Get-WtKey $d) } | Select-Object -First 1
    if ($same) { $null = $slots.Remove($same); $fills += , @($same, $d) } else { $pending.Add($d) }
  }
  foreach ($d in $pending) {
    if ($slots.Count -gt 0) { $s = $slots[0]; $slots.RemoveAt(0); $fills += , @($s, $d) } else { $adds += $d }
  }
  foreach ($f in $fills) { $tree = Set-WtLeafDir $tree $f[0].dir $f[1] }
  [pscustomobject]@{ Tree = $tree; ToRemove = $toRemove; Fills = $fills; Adds = $adds; NewWindow = $false; Holes = $holes.ToArray() }
}

# "รู" = กรอบของ pane ที่ปิดไป (สัดส่วนของหน้าต่าง ตอนก่อนปิด) — WT ยกพื้นที่นั้นให้พี่น้อง เราจำไว้ใน state
# เพื่อให้ pane ถัดไปลงตรงนั้น ไม่ใช่ไปผ่า pane ท้ายสุด (ผู้ใช้แจ้ง 2026-10-22: เพิ่มโปรแกรมแล้วไปลงช่องหลังสุดเสมอ)
function Get-WtLeafRect($tree, [string]$dir) {
  $hit = @(Get-WtRects $tree) | Where-Object { -not $_.leaf.bar -and (Get-WtKey $_.leaf.dir) -eq (Get-WtKey $dir) } | Select-Object -First 1
  if (-not $hit) { return $null }
  [pscustomobject]@{ x = $hit.x; y = $hit.y; w = $hit.w; h = $hit.h }
}

# ผ่า pane ที่กินรูไปมากสุด ให้ครึ่งใหม่มีขนาดเท่ารู: รูอยู่ขวา/ล่าง = pane ใหม่ลงที่รูพอดี, รูอยู่ซ้าย/บน
# (WT ต่อ pane ใหม่ได้แค่ขวา/ล่าง) = pane เดิมเลื่อนเข้ารู pane ใหม่ไปแทนที่เดิมของมัน — รูปกริดกลับเหมือนก่อนปิด
# รูคร่อมหลาย pane (ปิดทั้งคอลัมน์) ได้รูปใกล้เคียง · ผ่าแล้วได้ pane แคบ/เตี้ยกว่า 0.12 หรือรูปไม่เข้า = $null (ใช้ทางเดิม)
$script:WtMinPane = 0.12
function Get-WtHolePlan($tree, $hole) {
  if ($null -eq $hole) { return $null }
  $eps = 1e-6
  $rects = @(Get-WtRects $tree)
  $best = $null; $bestIdx = -1; $bestO = $null; $bestA = 0
  for ($i = 0; $i -lt $rects.Count; $i++) {
    $r = $rects[$i]
    if ($r.leaf.bar) { continue }
    $x0 = [math]::Max($r.x, [double]$hole.x); $x1 = [math]::Min($r.x + $r.w, [double]$hole.x + [double]$hole.w)
    $y0 = [math]::Max($r.y, [double]$hole.y); $y1 = [math]::Min($r.y + $r.h, [double]$hole.y + [double]$hole.h)
    if ($x1 - $x0 -le $eps -or $y1 - $y0 -le $eps) { continue }
    $a = ($x1 - $x0) * ($y1 - $y0)
    if ($a -gt $bestA + $eps) { $best = $r; $bestIdx = $i; $bestA = $a; $bestO = @($x0, $y0, ($x1 - $x0), ($y1 - $y0)) }
  }
  if ($null -eq $best) { return $null }
  $ox, $oy, $ow, $oh = $bestO
  $d = $null
  if ([math]::Abs($oh - $best.h) -lt $eps -and $ow -lt $best.w - $eps) {
    $d = 'V'; $frac = $ow / $best.w; $far = $ox -gt $best.x + $eps; $len = $best.w
  }
  elseif ([math]::Abs($ow - $best.w) -lt $eps -and $oh -lt $best.h - $eps) {
    $d = 'H'; $frac = $oh / $best.h; $far = $oy -gt $best.y + $eps; $len = $best.h
  }
  if ($d) {
    $f = if ($far) { $frac } else { 1 - $frac }
    if ($len * $f -ge $script:WtMinPane -and $len * (1 - $f) -ge $script:WtMinPane) {
      return [pscustomobject]@{ index = $bestIdx; leaf = $best.leaf; d = $d; f = $f }
    }
  }
  # รูปเดิมคืนไม่ได้ (เช่นปิดคอลัมน์ซ้ายสุด ทุกคอลัมน์ขยายตาม) — อย่างน้อยผ่าครึ่ง pane ที่กินรูไป ให้ลงใกล้ช่องเดิม
  $d = if ($best.w / 2 -ge $script:WtMinColWidth) { 'V' } else { 'H' }
  [pscustomobject]@{ index = $bestIdx; leaf = $best.leaf; d = $d; f = 0.5 }
}

# จะวาง pane ใหม่ตรงไหน: มีรู ($hole) → Get-WtHolePlan ก่อน · ไม่งั้นผ่า pane (ไม่ใช่แถบ) ที่พื้นที่ใหญ่สุด
# เสมอกันเอาตัวท้าย (ของใหม่ไปทางขวา/ล่าง) ผ่าแนวตั้งเป็นคอลัมน์ใหม่ถ้าครึ่งที่ได้ยังกว้าง ≥ 1/4 จอ
# (claude ได้ความสูงเต็ม) ไม่งั้นผ่าแนวนอน · คืน {index (ลำดับ in-order), leaf, d, f}
function Get-WtAddPlan($tree, $hole = $null) {
  $hp = Get-WtHolePlan $tree $hole
  if ($hp) { return $hp }
  $rects = @(Get-WtRects $tree)
  $best = $null; $bestIdx = -1
  for ($i = 0; $i -lt $rects.Count; $i++) {
    $r = $rects[$i]
    if ($r.leaf.bar) { continue }
    if ($null -eq $best -or ($r.w * $r.h) -ge ($best.w * $best.h) - 1e-6) { $best = $r; $bestIdx = $i }
  }
  if ($null -eq $best) { return $null }
  $d = if ($best.w / 2 -ge $script:WtMinColWidth) { 'V' } else { 'H' }
  [pscustomobject]@{ index = $bestIdx; leaf = $best.leaf; d = $d; f = 0.5 }
}

# argv ของ wt ที่ผ่า pane ตามแผน แล้วเปิด $pane ในครึ่งใหม่ — เดินโฟกัสตามลำดับใน tree ไม่ใช่ตำแหน่งบนจอ
function Get-WtAddArgv([string]$winName, $plan, $pane) {
  $argv = [System.Collections.Generic.List[string]]::new()
  $argv.Add('-w'); $argv.Add($winName)
  Add-WtSep $argv; $argv.Add('mf'); $argv.Add('first')
  for ($i = 0; $i -lt $plan.index; $i++) { Add-WtSep $argv; $argv.Add('mf'); $argv.Add('nextInOrder') }
  Add-WtSep $argv; $argv.Add('sp'); $argv.Add('-' + $plan.d)
  Add-Size $argv $plan.f
  Add-PaneArgs $argv $pane
  , $argv
}

# ต่อ pane ทีละตัว (หนึ่ง pane หนึ่งคำสั่ง wt: หลาย split ในคำสั่งเดียวเข้าหน้าต่างที่รันอยู่ wt ทำเร็วกว่าที่
# pane ใหม่จะรับโฟกัส split ถัดไปลงผิด pane — เจอจริง 2026-08-29) ใช้รูล่าสุดก่อน (เพิ่งปิด = ที่ผู้ใช้คาดว่าจะลง)
# คืน {Tree, Holes (รูที่ยังไม่ถูกเติม)}
function Add-WtPanes([string]$winName, $tree, $newPanes, $holes = @()) {
  $wt = Get-Command wt.exe -ErrorAction SilentlyContinue
  if (-not $wt) { Die 'ไม่เจอ wt.exe' }
  $holes = [System.Collections.Generic.List[object]]::new([object[]]@($holes | Where-Object { $_ }))
  foreach ($pane in @($newPanes)) {
    $hole = $null
    if ($holes.Count -gt 0) { $hole = $holes[$holes.Count - 1]; $holes.RemoveAt($holes.Count - 1) }
    $plan = Get-WtAddPlan $tree $hole
    if ($null -eq $plan) { Die 'กริดว่าง ต่อ pane ไม่ได้' }
    $argv = Get-WtAddArgv $winName $plan $pane
    & $wt.Source @argv
    Start-Sleep -Milliseconds 450
    $tree = Split-WtLeaf $tree $plan.leaf $plan.d $plan.f (New-WtLeaf $pane.Dir)
  }
  [pscustomobject]@{ Tree = $tree; Holes = $holes.ToArray() }
}

function Resolve-Pane([string]$token, $cfg, [string]$defaultAgent, [switch]$Resume) {
  $agentId = $defaultAgent
  $name = $token
  $cut = $token.LastIndexOf(':')
  if ($cut -gt 0) {
    $tail = $token.Substring($cut + 1)
    if ($cfg.AgentIds -contains $tail) { $agentId = $tail; $name = $token.Substring(0, $cut) }
  }
  if ($cfg.AgentIds -notcontains $agentId) {
    Die "ไม่รู้จัก agent '$agentId' — มีแค่ $($cfg.AgentIds -join ', ')"
  }

  if ($name -match '[\\/]' -or $name -match '^[A-Za-z]:$') { $dir = $name }
  else { $dir = Find-WtProjectDir $name }
  if (-not (Test-Path $dir)) { Die "ไม่เจอโฟลเดอร์ $dir (project '$name')" }
  $dir = (Resolve-Path $dir).Path.TrimEnd('\')
  $label = Split-Path $dir -Leaf

  $a = $cfg.AgentCfg.$agentId
  # requiresRoot: รับได้ทั้ง string เดี่ยวและ list
  if ($a.PSObject.Properties.Name -contains 'requiresRoot') {
    $roots = @($a.requiresRoot) | Where-Object { $_ }
    $ok = $false
    foreach ($r in $roots) {
      $r = $r.TrimEnd('\')
      if ($dir -ieq $r -or $dir.StartsWith($r + '\', [StringComparison]::OrdinalIgnoreCase)) { $ok = $true }
    }
    if (-not $ok) { Die "agent '$agentId' รับเฉพาะ project ใต้ $($roots -join ' หรือ ') — '$label' อยู่ที่ $dir" }
  }
  if ($a.PSObject.Properties.Name -contains 'requiresCli') {
    $cli = [Environment]::ExpandEnvironmentVariables($a.requiresCli)
    if (-not (Test-Path $cli)) { Write-Host "! ไม่เจอ $cli — pane '$label' อาจเปิดแล้วดับ" -ForegroundColor Yellow }
  }

  $project = [pscustomobject]@{ Label = $label; Dir = $dir }
  [pscustomobject]@{
    Label = $label
    Dir   = $dir
    Agent = $agentId
    Cmd   = Get-PaneCommand $project $agentId -Resume:$Resume
  }
}

# ชื่อสั้น -> โฟลเดอร์: <root>\<name> ก่อน แล้ว <root>\*\<name> (เช่น demo) ไม่สนตัวพิมพ์
function Find-WtProjectDir([string]$name) {
  foreach ($root in $script:WtRoots) {
    $hit = Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -ieq $name } | Select-Object -First 1
    if ($hit) { return $hit.FullName }
  }
  foreach ($root in $script:WtRoots) {
    foreach ($d in (Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue)) {
      $hit = Get-ChildItem -LiteralPath $d.FullName -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -ieq $name } | Select-Object -First 1
      if ($hit) { return $hit.FullName }
    }
  }
  Die "ไม่เจอโฟลเดอร์ '$name' ใต้ $($script:WtRoots -join ', ') — ใส่ path เต็มแทน"
}

function Get-RowsPerColumn([int]$n) {
  # 4 = สี่คอลัมน์แถวเดียว ไม่ใช่ 2x2 (ผู้ใช้ยืนยัน 2026-09-15): pane เตี้ยครึ่งจอทำให้ TUI ของ claude
  # ม้วนกล่องตัวเอง แลกความกว้างที่หายไปแล้วได้ความสูงเต็มจอคุ้มกว่า — กว้างเท่ากับคอลัมน์ของกริด 7-9
  if ($n -le 4) { $cols = $n }
  elseif ($n -le 6) { $cols = [math]::Min(3, [int][math]::Ceiling($n / 2)) }
  else { $cols = 4 }
  $base = [int][math]::Floor($n / $cols)
  $extra = $n % $cols
  @(0..($cols - 1) | ForEach-Object { $base + $(if ($_ -lt $extra) { 1 } else { 0 }) })
}

function Add-Size($argvList, [double]$fraction) {
  $argvList.Add('--size')
  $argvList.Add($fraction.ToString('0.###', [cultureinfo]::InvariantCulture))
}

# marker ยัง "มีชีวิต" ก็ต่อเมื่อ pid ยังอยู่ *และ* เป็น process เดิมจริง ๆ — pid เพียว ๆ ไม่พอ:
# Windows หมุน pid กลับมาใช้ซ้ำภายในวันเดียว marker ค้างจากเมื่อวานจึงชี้ไปโดน process คนอื่นได้
# (2026-08-29: pane เมื่อวาน pid 9008/19384 กลายเป็น extension-host/OpenConsole วันนี้ →
#  console โชว์ 2 session ผี, restore ตอบ "เปิดอยู่แล้ว", Add-PanesSurgical นับ pane ผิด)
# เทียบ StartTime กับ procStart ใน marker: ตรง = pane เดิม, ต่าง = pid ซ้ำ ทิ้ง marker
# marker รุ่นเก่าไม่มี procStart → ยอมรับเฉพาะที่ชื่อ process เป็น pwsh และเกิดใกล้ ๆ เวลา started
function Test-WtMarkerAlive($m) {
  $proc = $null
  try { $proc = Get-Process -Id $m.pid -ErrorAction Stop } catch { return $false }
  if ($m.PSObject.Properties.Name -contains 'procStart' -and $m.procStart) {
    try { return ($proc.StartTime.ToString('o') -eq ([datetime]$m.procStart).ToString('o')) }
    catch { return $false }
  }
  if ($proc.ProcessName -notmatch '^pwsh') { return $false }
  if (-not $m.started) { return $false }
  try { return ([math]::Abs((($proc.StartTime) - ([datetime]$m.started)).TotalSeconds) -le 30) }
  catch { return $false }
}

# อ่าน $env:TEMP\wtgrid\*.json, ทิ้งไฟล์ที่ pid ตายแล้ว/ถูก pid ซ้ำสวม/อ่านไม่ได้, คืนเฉพาะที่ยังมีชีวิต
function Get-WtSessions {
  $dir = Join-Path $env:TEMP 'wtgrid'
  if (-not (Test-Path $dir)) { return @() }
  $sessions = @()
  Get-ChildItem $dir -Filter '*.json' -ErrorAction SilentlyContinue | ForEach-Object {
    $m = $null
    try { $m = Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
    if (-not $m -or -not $m.pid) { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue; return }
    if (-not (Test-WtMarkerAlive $m)) { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue; return }
    $sessions += $m
  }
  # ห้ามใช้ unary comma ที่นี่ — ผู้เรียกห่อ @(Get-WtSessions) อยู่แล้ว, comma ซ้อนกันทำให้ได้
  # array-of-1-array (foreach เห็นแค่ 1 รอบ แล้ว PowerShell auto-enumerate property ข้ามอาเรย์ในกลายเป็น System.Object[])
  return $sessions
}

# state ถาวรของกริดล่าสุด (อยู่รอด reboot/ปิดหน้าต่าง WT ต่างจาก %TEMP%\wtgrid ที่เป็นแค่ marker
# ของ session ที่ยังมีชีวิต) — เก็บ dir/agent ต่อ pane + ชื่อหน้าต่าง WT ที่ wtgrid-apply.ps1 ใช้
# ยิง 'wt -w <ชื่อ>' กลับเข้าหน้าต่างเดิมตอนเพิ่ม pane
function Get-WtGridStatePath { Join-Path $env:LOCALAPPDATA 'wtgrid\last-session.json' }

# saved state = "กริดที่ไม่ว่างล่าสุด" ไม่ใช่ "สถานะปัจจุบัน" — เขียนทับด้วยลิสต์เปล่าไม่ได้เด็ดขาด:
# ตอนที่ pane หายหมดคือตอนที่ restore point มีค่าที่สุด (2026-08-29: refresh บนกริดเปล่าเกือบล้าง
# saved state ทิ้ง เหลือ "ไม่มี saved state ให้ restore" ทั้งที่นั่นคือสิ่งเดียวที่ผู้ใช้ต้องการ)
# $clean = กริดยังเป็นรูปมาตรฐานของ Get-RowsPerColumn (เปิดใหม่เท่านั้น) · $tree = โครง pane ปัจจุบัน
# (ดู New-WtGridTree) ที่ wtgrid-apply.ps1 ใช้วาง pane ใหม่โดยไม่แตะตัวเดิม
# $holes = กรอบ pane ที่ปิดไปแล้วยังไม่มีอะไรมาเติม (Get-WtHolePlan) — เปิดกริดใหม่ = ไม่มีรู
function Save-WtGridState($panes, [string]$winName, [bool]$clean = $true, $tree = $null, $holes = @()) {
  $statePath = Get-WtGridStatePath
  $entries = @($panes | Where-Object { $_.Dir } | ForEach-Object {
    [pscustomobject]@{ dir = $_.Dir; agent = $_.Agent }
  })
  if ($entries.Count -eq 0) { return }
  $state = [pscustomobject]@{ savedAt = (Get-Date).ToString('o'); window = $winName; clean = $clean; panes = $entries; tree = $tree; holes = @($holes) }
  try {
    New-Item -ItemType Directory -Force -Path (Split-Path $statePath -Parent) | Out-Null
    $state | ConvertTo-Json -Depth 40 | Set-Content -Path $statePath -Encoding UTF8
  }
  catch {}
}

function Get-WtGridState {
  $statePath = Get-WtGridStatePath
  if (-not (Test-Path $statePath)) { return $null }
  try { $raw = Get-Content $statePath -Raw -Encoding UTF8 | ConvertFrom-Json } catch { return $null }
  if (-not $raw -or -not $raw.panes) { return $null }
  $raw
}

# --- pane background color: ดู "กำลังทำงาน" ผ่าน process tree ------------------
$script:WtShellNames = @('bash', 'sh', 'cmd', 'wsl')

# รายการ process ทั้งเครื่องผ่าน CreateToolhelp32Snapshot แทน Get-CimInstance Win32_Process:
# WMI กิน ~130ms ต่อครั้ง (บวก CPU ฝั่ง WmiPrvSE) และ watcher ของทุก pane เรียกทุก 700ms —
# 8 pane = เกือบ 1 core ตลอดเวลาแค่เพื่อเช็คสี (วัดจริง 2026-09-29) Toolhelp ~ไม่กี่ ms
# Add-Type คอมไพล์ครั้งเดียวต่อ process; คอมไพล์ไม่ผ่านถอยไปใช้ WMI แบบเดิม
function Get-WtProcessTable {
  if (-not ('WtGrid.ProcSnap' -as [type])) {
    try {
      Add-Type -ErrorAction Stop -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
namespace WtGrid {
  public class ProcRow { public int ProcessId; public int ParentProcessId; public string Name; }
  public static class ProcSnap {
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    struct PROCESSENTRY32W {
      public uint dwSize; public uint cntUsage; public uint th32ProcessID; public IntPtr th32DefaultHeapID;
      public uint th32ModuleID; public uint cntThreads; public uint th32ParentProcessID; public int pcPriClassBase;
      public uint dwFlags; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string szExeFile;
    }
    [DllImport("kernel32.dll", SetLastError = true)] static extern IntPtr CreateToolhelp32Snapshot(uint flags, uint pid);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern bool Process32FirstW(IntPtr h, ref PROCESSENTRY32W e);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern bool Process32NextW(IntPtr h, ref PROCESSENTRY32W e);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    public static List<ProcRow> All() {
      var list = new List<ProcRow>();
      IntPtr h = CreateToolhelp32Snapshot(2, 0);
      if (h == IntPtr.Zero || h == new IntPtr(-1)) return list;
      try {
        var e = new PROCESSENTRY32W(); e.dwSize = (uint)Marshal.SizeOf(typeof(PROCESSENTRY32W));
        for (bool ok = Process32FirstW(h, ref e); ok; ok = Process32NextW(h, ref e))
          list.Add(new ProcRow { ProcessId = (int)e.th32ProcessID, ParentProcessId = (int)e.th32ParentProcessID, Name = e.szExeFile });
      } finally { CloseHandle(h); }
      return list;
    }
  }
}
'@
    }
    catch {
      return @(Get-CimInstance Win32_Process -Property ProcessId, ParentProcessId, Name -ErrorAction SilentlyContinue)
    }
  }
  [WtGrid.ProcSnap]::All()
}

function Get-WtDescendantPids([int]$rootPid) {
  $all = @(Get-WtProcessTable)
  $byParent = @{}
  foreach ($p in $all) {
    $pp = [int]$p.ParentProcessId
    if (-not $byParent.ContainsKey($pp)) { $byParent[$pp] = [System.Collections.Generic.List[object]]::new() }
    $byParent[$pp].Add($p)
  }
  $result = [System.Collections.Generic.List[object]]::new()
  $queue = [System.Collections.Generic.Queue[int]]::new()
  $queue.Enqueue($rootPid)
  $seen = @{ $rootPid = $true }
  while ($queue.Count -gt 0) {
    $cur = $queue.Dequeue()
    if ($byParent.ContainsKey($cur)) {
      foreach ($child in $byParent[$cur]) {
        $cpid = [int]$child.ProcessId
        if ($seen.ContainsKey($cpid)) { continue }
        $seen[$cpid] = $true
        $result.Add($child)
        $queue.Enqueue($cpid)
      }
    }
  }
  $result
}

# "เบื้องหลังยังทำงาน" = มี shell (bash/sh/cmd/wsl) เป็นลูกหลานของ pane นี้ยังไม่ตาย — ตั้งใจไม่รวม
# pwsh/powershell/node เพราะ MCP server หรือ helper process อื่นที่ค้างอยู่ตลอด session ไม่ใช่
# "งานเบื้องหลัง" ที่ควรเตือน (จะกลายเป็นเหลืองค้างตลอดถ้ารวมด้วย)
# ยกเว้น: pwsh/powershell ที่เป็นลูกตรงของ claude.exe = PowerShell tool ของ Claude (shell หลักบนเครื่องนี้)
# ไม่ใช่ helper ค้าง — ไม่นับตัวนี้ pane ที่สั่งงานผ่าน PowerShell tool จะไม่เคยขึ้นเหลืองเลย (2026-11-11)
function Test-WtBackgroundShell([int]$rootPid) {
  $desc = @(Get-WtDescendantPids $rootPid)
  $claudeIds = @{}
  foreach ($p in $desc) { if ($p.Name -eq 'claude.exe') { $claudeIds[[int]$p.ProcessId] = $true } }
  foreach ($p in $desc) {
    $nm = ($p.Name -replace '\.exe$', '').ToLowerInvariant()
    if ($script:WtShellNames -contains $nm) { return $true }
    if (($nm -eq 'pwsh' -or $nm -eq 'powershell') -and $claudeIds.ContainsKey([int]$p.ParentProcessId)) { return $true }
  }
  $false
}

# ธง <pane>.busy (wtgrid_busy_hook.py: on ตอน UserPromptSubmit, off ตอน Stop) = กำลังอยู่ในเทิร์น
# Esc กลางเทิร์นไม่ยิง Stop ธงจึงค้างได้ — กันด้วย CPU ของ claude.exe: ระหว่างเทิร์น spinner วาดตลอด
# (~45 ms/s) ว่างจริงแทบ 0 (วัด 2026-11-11: 8 pane ว่าง × 6 ครั้ง ค่าสูงสุดครั้งเดียว 31) จึงดูค่าเฉลี่ย
# ทั้งหน้าต่าง ไม่ใช่ครั้งเดียว — ข้อมูลยังไม่ครบหน้าต่าง = เชื่อธงไว้ก่อน
$script:WtBusyCpuWindow = 10       # จำนวนรอบ poll (~7 วินาที)
$script:WtBusyCpuMinMsPerSec = 15
function Test-WtBusy([bool]$Flag, [double[]]$CpuMsPerSec) {
  if (-not $Flag) { return $false }
  $w = @($CpuMsPerSec | Select-Object -Last $script:WtBusyCpuWindow)
  if ($w.Count -lt $script:WtBusyCpuWindow) { return $true }
  (($w | Measure-Object -Average).Average -ge $script:WtBusyCpuMinMsPerSec)
}

# สี background ต่อสถานะ pane — เกือบดำทั้งคู่ ให้เข้ากับ scheme "wtgrid" (#0B0B0D) ปรับได้ตรงนี้จุดเดียว
$script:WtColorFg = '#3E1414'   # กำลังทำงาน (foreground, Claude กำลังวาดแถบถี่ ๆ)
$script:WtColorBg = '#3E3410'   # เทิร์นจบแล้วแต่ยังมี shell ทำงานเบื้องหลัง
$script:WtColorJob = '#144824'  # มี `autohandoff.py run` (งานยาวๆ แบบ headless) ของโฟลเดอร์นี้ยังวิ่งอยู่
$script:WtColorDone = '#142C6C' # loop นั้นจบแล้ว — ค้างจนผู้ใช้กลับมาใช้ pane (fg) ครั้งถัดไป
$script:WtColorQueue = '#441458' # `autohandoff.py run --after-pid` รอคิวอยู่ (ม่วง ไม่ซ้ำสีอื่น)
$script:WtColorPollMs = 700

# ตัดสินสถานะ pane 1 รอบ poll — $Memo (hashtable) จำ jobWas/done ข้ามรอบ
# ลำดับ: fg แดง > job เขียว > queue ม่วง > done น้ำเงิน > bg เหลือง > idle
function Step-WtPaneState([hashtable]$Memo, [bool]$Fg, [bool]$JobLive, [scriptblock]$BgTest, [bool]$Queued = $false) {
  if ($Memo.jobWas -and -not $JobLive) { $Memo.done = $true }
  $Memo.jobWas = $JobLive
  if ($Fg) { $Memo.done = $false; return 'fg' }
  if ($JobLive) { return 'job' }
  if ($Queued) { return 'queue' }
  if ($Memo.done) { return 'done' }
  if ($BgTest -and (& $BgTest)) { return 'bg' }
  'idle'
}

# marker ที่ tools\autohandoff.py::live_marker เขียน — ชื่อไฟล์ต้องคำนวณแบบเดียวกันเป๊ะ
# (full path ตัวเล็ก, ทุกตัวที่ไม่ใช่ a-z0-9 → '-') ไฟล์เก็บ PID ของ loop
function Get-WtAutohandoffMarker([string]$Dir) {
  $k = [System.IO.Path]::GetFullPath($Dir).TrimEnd('\').ToLowerInvariant() -replace '[^a-z0-9]', '-'
  Join-Path $env:USERPROFILE ".claude\autohandoff_live\$k.pid"
}

# loop ยังอยู่จริง = marker มี + PID นั้นยังเป็น python (กัน marker ค้างตอน loop ถูก kill แล้ว PID ถูกใช้ซ้ำ)
function Test-WtAutohandoffLive([string]$MarkerPath) {
  if (-not $MarkerPath -or -not [System.IO.File]::Exists($MarkerPath)) { return $false }
  try {
    $procId = [int]([System.IO.File]::ReadAllText($MarkerPath).Trim())
    $p = [System.Diagnostics.Process]::GetProcessById($procId)
    return ($p.ProcessName -like 'python*' -or $p.ProcessName -eq 'py')
  }
  catch { return $false }
}

# pane เปิดใหม่ (⇢ wtgrid / grid ใหม่) หลัง loop จบไปแล้ว: memo ใหม่ไม่รู้ว่าเคยมี loop
# อ่าน <dir>.run.json (autohandoff.py::run_record) — มี ended ภายใน 24 ชม. = เริ่มที่สถานะ done (น้ำเงิน)
function Test-WtLoopEndedRecently([string]$RecordPath, [double]$Hours = 24) {
  if (-not $RecordPath -or -not [System.IO.File]::Exists($RecordPath)) { return $false }
  try {
    $r = [System.IO.File]::ReadAllText($RecordPath) | ConvertFrom-Json
    if (-not $r.ended) { return $false }
    # pwsh 7 ConvertFrom-Json turns ISO strings into [datetime] already; 5.1 leaves a string
    $ended = if ($r.ended -is [datetime]) { $r.ended } else { [datetime]::ParseExact([string]$r.ended, 'yyyy-MM-ddTHH:mm:ss', $null) }
    return ((Get-Date) - $ended).TotalHours -lt $Hours
  }
  catch { return $false }
}

# เริ่ม watcher แยก thread (ThreadJob = คนละ runspace แต่ process/console เดียวกัน — ไม่ใช่ process
# แยกที่ต้องแย่ง console กับ pane อื่น) วน poll เงียบ ๆ แล้วยิง OSC 11 เฉพาะตอนสถานะเปลี่ยนจริง
# (edge-triggered) ไม่ใช่ทุกรอบ poll — ลดจำนวนครั้งที่เขียนแทรกจอ claude ให้เหลือน้อยที่สุด
# สัญญาณ "กำลังทำงาน (foreground)" ยืมของที่มีอยู่แล้ว: statusline.ps1 เขียนทับ
# $env:WEBTERM_STATUS_DIR\<PID>.json ทุกครั้งที่ Claude วาดแถบ (~300ms
# ระหว่าง generate) — LastWriteTime ของไฟล์นั้นจึงเป็นสัญญาณ
# real-time โดยไม่ต้องแก้ statusline.ps1 เลย ห่อ try/catch ทั้งก้อน: ThreadJob module หาย/พัง
# ต้องไม่ทำให้ pane เปิดไม่ได้
function Start-WtPaneColorWatcher([int]$PaneId, [string]$StatusDir, [string]$Dir) {
  $libPath = Join-Path $script:WtGridRoot 'wtgrid-lib.ps1'
  $fgHex = $script:WtColorFg
  $bgHex = $script:WtColorBg
  $jobHex = $script:WtColorJob
  $doneHex = $script:WtColorDone
  $queueHex = $script:WtColorQueue
  $jobMarker = if ($Dir) { Get-WtAutohandoffMarker $Dir } else { $null }
  # autohandoff.py::queued_marker — ชื่อเดียวกับ .pid แค่นามสกุล .queued
  $queueMarker = if ($jobMarker) { [System.IO.Path]::ChangeExtension($jobMarker, '.queued') } else { $null }
  $doneAtOpen = Test-WtLoopEndedRecently $(if ($jobMarker) { [System.IO.Path]::ChangeExtension($jobMarker, '.run.json') })
  $pollMs = $script:WtColorPollMs
  try {
    Start-ThreadJob -ScriptBlock {
      . $using:libPath
      $paneId = $using:PaneId
      $snapFile = Join-Path $using:StatusDir ("$paneId.json")
      $clearedFile = Join-Path $env:TEMP "wtgrid\$paneId.cleared"
      $fgHex = $using:fgHex; $bgHex = $using:bgHex; $pollMs = $using:pollMs
      $jobHex = $using:jobHex; $doneHex = $using:doneHex; $jobMarker = $using:jobMarker
      $queueHex = $using:queueHex; $queueMarker = $using:queueMarker
      $esc = [char]27; $bel = [char]7
      $busyFile = Join-Path $env:TEMP "wtgrid\$paneId.busy"
      $state = 'idle'
      $memo = @{ jobWas = $false; done = [bool]$using:doneAtOpen }
      $cpu = [System.Collections.Generic.List[double]]::new()
      $claudeProc = $null; $lastCpuMs = -1.0; $lastAt = Get-Date; $lastSent = Get-Date
      while ($true) {
        Start-Sleep -Milliseconds $pollMs
        # /clear ของ claude ไม่ล้าง scrollback ของ WT — hook wtgrid_clear_hook.py วางธง ที่นี่ยิง ESC[3J
        # (ล้างเฉพาะ scrollback ไม่แตะจอที่เห็น) รอ claude วาดจอใหม่เสร็จก่อน ไม่งั้นจอเก่าถูกดันขึ้น scrollback อีก
        if ([System.IO.File]::Exists($clearedFile)) {
          try { [System.IO.File]::Delete($clearedFile) } catch {}
          Start-Sleep -Milliseconds 800
          try { [Console]::Out.Write("$esc[3J") } catch {}
        }
        $fg = $false
        if (Test-Path $snapFile) {
          try { $fg = ((Get-Date) - (Get-Item $snapFile).LastWriteTime).TotalSeconds -lt 1.5 } catch {}
        }
        $flag = [System.IO.File]::Exists($busyFile)
        if ($flag) {
          try {
            if (-not $claudeProc -or $claudeProc.HasExited) {
              $claudeProc = $null; $lastCpuMs = -1.0; $cpu.Clear()
              $c = Get-WtDescendantPids $paneId | Where-Object { $_.Name -eq 'claude.exe' } | Select-Object -First 1
              if ($c) { $claudeProc = [System.Diagnostics.Process]::GetProcessById([int]$c.ProcessId) }
            }
            if ($claudeProc) {
              $claudeProc.Refresh()
              $now = Get-Date; $ms = $claudeProc.TotalProcessorTime.TotalMilliseconds
              if ($lastCpuMs -ge 0) { $cpu.Add(($ms - $lastCpuMs) / [math]::Max(0.1, ($now - $lastAt).TotalSeconds)) }
              $lastCpuMs = $ms; $lastAt = $now
              while ($cpu.Count -gt 30) { $cpu.RemoveAt(0) }
            }
          } catch {}
          $fg = $fg -or (Test-WtBusy $true $cpu.ToArray())
        }
        else { $cpu.Clear(); $lastCpuMs = -1.0 }
        $want = Step-WtPaneState $memo $fg (Test-WtAutohandoffLive $jobMarker) { Test-WtBackgroundShell $paneId } (Test-WtAutohandoffLive $queueMarker)
        # ยิงซ้ำทุก ~2 วิระหว่างที่ไม่ใช่ idle: สีหายเองกลางเทิร์นทั้งที่สถานะไม่เปลี่ยน (เจอ 2026-11-11
        # pane ทำงาน 9 นาทีกลับเป็นสีปกติ — สงสัย claude วาดจอใหม่แล้ว reset สี) edge-trigger อย่างเดียวจึงไม่พอ
        $stale = ($want -ne 'idle') -and (((Get-Date) - $lastSent).TotalSeconds -ge 2)
        if ($want -ne $state -or $stale) {
          $state = $want; $lastSent = Get-Date
          $seq = switch ($want) {
            'fg' { "$esc]11;$fgHex$bel" }
            'job' { "$esc]11;$jobHex$bel" }
            'done' { "$esc]11;$doneHex$bel" }
            'queue' { "$esc]11;$queueHex$bel" }
            'bg' { "$esc]11;$bgHex$bel" }
            default { "$esc]111$bel" }
          }
          try { [Console]::Out.Write($seq) } catch {}
        }
      }
    }
  }
  catch { $null }
}

function Stop-WtPaneColorWatcher($job, [int]$PaneId = 0) {
  # claude จบ/ถูกปิดกลางเทิร์น Stop hook ไม่ทัน — ล้างธง busy ของ pane นี้เอง (ไฟล์ที่ระบบนี้สร้างเอง)
  if ($PaneId) { try { [System.IO.File]::Delete((Join-Path $env:TEMP "wtgrid\$PaneId.busy")) } catch {} }
  if (-not $job) { return }
  try { Stop-Job $job -ErrorAction SilentlyContinue } catch {}
  try { Remove-Job $job -Force -ErrorAction SilentlyContinue } catch {}
  try { [Console]::Out.Write("$([char]27)]111$([char]7)") } catch {}
}

# --- แถบสถานะล่างกริด: ค่ารวมที่ทุก pane เหมือนกัน (CPU/RAM/limit) ---------------------
# statusline.ps1 ของแต่ละ pane ไม่วาดค่าพวกนี้เมื่อเห็น WEBTERM_* (wtgrid-pane.ps1 ตั้งให้) แต่เขียน
# snapshot "<pid>.json" ลงโฟลเดอร์นี้ทุกครั้งที่วาดแถบ — wtgrid-bar.ps1 อ่านรวมแล้วโชว์ครั้งเดียว
function Get-WtStatusDir { Join-Path $env:TEMP 'claude\wtgrid-status' }

# "<pid>" -> snapshot เฉพาะ session ที่ยังมีชีวิต เปิดเฉพาะไฟล์ของ pid นั้น ๆ (ไฟล์ของ pane ที่ตายแล้ว
# สะสมหลายร้อยไฟล์ ไล่ทั้งโฟลเดอร์ทุกรอบ = กิน CPU) อ่านชนตอนเขียน = parse พัง ข้ามไป รอบหน้าได้เอง
function Get-WtSnapshots($sessions) {
  $map = @{}
  $dir = Get-WtStatusDir
  if (-not (Test-Path $dir)) { return $map }
  foreach ($s in @($sessions)) {
    $key = "$($s.pid)"
    $path = Join-Path $dir "$key.json"
    if (-not [System.IO.File]::Exists($path)) { continue }
    $snap = $null
    try { $snap = [System.IO.File]::ReadAllText($path) | ConvertFrom-Json } catch { continue }
    if (-not $snap -or [string]$snap.session -ne $key) { continue }
    $map[$key] = $snap
  }
  $map
}

# snapshot ทุกไฟล์ที่เขียนภายใน $maxAgeSec (ทุกหน้าต่าง ไม่ใช่แค่กริดนี้) — limit เป็นค่าระดับบัญชี
# pane ไหนเพิ่งคุย API ก็รู้ค่าล่าสุด · ดูแค่ LastWriteTime ก่อน เปิดเฉพาะไฟล์สด (โฟลเดอร์มีไฟล์ตายหลายร้อย)
function Get-WtFreshSnapshots([int]$maxAgeSec = 900) {
  $dir = Get-WtStatusDir
  if (-not [System.IO.Directory]::Exists($dir)) { return @() }
  $cut = [DateTime]::UtcNow.AddSeconds(-$maxAgeSec)
  $out = @()
  foreach ($f in [System.IO.DirectoryInfo]::new($dir).EnumerateFiles('*.json')) {
    if ($f.LastWriteTimeUtc -lt $cut) { continue }
    try { $snap = [System.IO.File]::ReadAllText($f.FullName) | ConvertFrom-Json } catch { continue }
    if ($snap -and [string]$snap.session -eq $f.BaseName) { $out += $snap }
  }
  $out
}

# limit เป็นค่าระดับบัญชีแต่แต่ละ pane รายงานไม่ครบพร้อมกัน (wk มาหลัง 5h, pane ใหม่ยังไม่มีเลย) —
# รวมรายบัคเก็ต ไม่ใช่เอาทั้งก้อนจาก snapshot ใหม่สุด (บั๊กจริง 2026-09-15: wk หาย)
# ภายในรอบ reset เดียวกัน usage มีแต่เพิ่ม → เอาค่าสูงสุด ไม่ใช่ค่าของ snapshot ใหม่สุด: pane ว่างวาด
# statusline ใหม่ด้วยค่าจาก API call สุดท้ายของมัน (บั๊กจริง 2026-12-02: แถบ 39% ขณะจริง 76%)
# รอบ reset ใหม่กว่า (resetsAt มากกว่าเกิน 5 นาที) ชนะรอบเก่าเสมอ · $extra = snapshot หน้าต่างอื่น นับแค่ limit
function Get-WtRollup($snaps, $extra = @()) {
  $all = @($snaps.Values)
  $newest = $null
  $cost = 0.0
  foreach ($s in $all) {
    if (-not $newest -or [int64]$s.ts -gt [int64]$newest.ts) { $newest = $s }
    $c = 0.0
    if ([double]::TryParse([string]$s.cost, [ref]$c)) { $cost += $c }
  }
  $byLbl = [ordered]@{}
  foreach ($s in ($all + @($extra) | Where-Object { $_ } | Sort-Object { [int64]$_.ts })) {
    foreach ($lim in @($s.limits)) {
      if (-not $lim -or -not $lim.lbl -or $null -eq $lim.pct) { continue }
      $k = [string]$lim.lbl
      $cur = $byLbl[$k]
      if ($cur -and $cur.resetsAt -and $lim.resetsAt) {
        $d = [int64]$lim.resetsAt - [int64]$cur.resetsAt
        if ($d -lt -300) { continue }                                          # รอบเก่ากว่า
        if ($d -le 300 -and [double]$lim.pct -lt [double]$cur.pct) { continue } # รอบเดียวกัน ค่าต่ำกว่า = ค้าง
      }
      $byLbl[$k] = $lim
    }
  }
  # ลำดับคงที่ ไม่งั้นแถบสลับที่ทุกครั้งที่ pane คนละตัวรายงานเข้ามา
  $limits = @()
  foreach ($k in @('5h', 'wk', 'opus', 'all')) {
    if ($byLbl.Contains($k)) { $limits += $byLbl[$k]; $byLbl.Remove($k) }
  }
  foreach ($k in @($byLbl.Keys)) { $limits += $byLbl[$k] }
  [pscustomobject]@{
    Cost   = $cost
    From   = $all.Count
    Limits = $limits
    Ts     = if ($newest) { [int64]$newest.ts } else { $null }
  }
}

# countdown 45m / 3h40m / 6d12h — คิดจาก resetsAt ในเครื่อง จึงเดินต่อแม้ snapshot ค้าง
function Format-WtCountdown($resetsAt) {
  if (-not $resetsAt) { return '' }
  $s = [int64]$resetsAt - [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
  if ($s -lt 0) { $s = 0 }
  $h = [math]::Floor($s / 3600); $m = [math]::Floor(($s % 3600) / 60)
  if ($h -ge 48) { return ('{0}d{1}h' -f [math]::Floor($h / 24), ($h % 24)) }
  if ($h -gt 0) { return ('{0}h{1}m' -f $h, $m) }
  ('{0}m' -f $m)
}

# อายุ snapshot — ค่า limit มาจาก Claude เฉพาะตอน pane มี activity ต้องกำกับไว้ ไม่งั้นอ่านผิดว่า real-time
function Format-WtAge($ts) {
  if (-not $ts) { return '' }
  $s = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - [int64]$ts
  if ($s -lt 0) { $s = 0 }
  if ($s -lt 60) { return ('{0}s' -f [int]$s) }
  if ($s -lt 3600) { return ('{0}m' -f [int][math]::Floor($s / 60)) }
  if ($s -lt 86400) { return ('{0}h' -f [int][math]::Floor($s / 3600)) }
  ('{0}d' -f [int][math]::Floor($s / 86400))
}

# สี/สัญลักษณ์ชุดเดียวกับ ~\.claude\statusline.ps1
function Get-WtGradeRgb($pct) {
  if ($null -eq $pct) { return '130;135;148' }
  $v = [double]$pct
  if ($v -ge 80) { return '255;59;59' }
  if ($v -ge 50) { return '250;204;21' }
  '45;212;191'
}

# บรรทัดเดียวของแถบ — ลดรายละเอียดทีละขั้นจนพอดี $width (ไม่นับ ANSI):
# 0 เต็ม · 1 ตัด cost/pane/อายุ · 2 ตัด GB · 3 ตัดแถบ ▓ · 4 ตัด countdown · สุดท้ายตัดท้ายทิ้ง
# $sys = @{ Cpu; Ram; RamUsedGB; RamTotalGB } (ค่าไหน $null = โชว์ —)
function Format-WtBarLine($sys, $roll, [int]$paneCount, [int]$width) {
  $e = [char]27
  $R = "$e[0m"
  $grey = "$e[38;2;130;135;148m"
  $white = "$e[38;2;230;230;235m"
  $sep = " $grey$([char]0x2502)$R "
  $full = [string][char]0x2588; $empty = [string][char]0x2591

  function Seg([string]$lbl, $pct, [string]$extra, [bool]$bar) {
    $col = "$e[38;2;$(Get-WtGradeRgb $pct)m"
    $s = "$white$lbl$R "
    if ($bar) {
      $f = 0; if ($null -ne $pct) { $f = [int][math]::Floor([double]$pct * 4 / 100) }
      $f = [math]::Max(0, [math]::Min(4, $f))
      $s += "$col$($full * $f)$grey$($empty * (4 - $f))$R "
    }
    $s += if ($null -eq $pct) { "$grey$([char]0x2014)$R" } else { "$col$([int][math]::Round([double]$pct))%$R" }
    if ($extra) { $s += " $grey$extra$R" }
    $s
  }

  for ($lvl = 0; $lvl -le 4; $lvl++) {
    $segs = @()
    $gb = ''
    if ($lvl -lt 2 -and $null -ne $sys.RamUsedGB -and $sys.RamTotalGB) { $gb = '{0}/{1}G' -f [int]$sys.RamUsedGB, [int]$sys.RamTotalGB }
    $segs += Seg 'CPU' $sys.Cpu '' ($lvl -lt 3)
    $segs += Seg 'RAM' $sys.Ram $gb ($lvl -lt 3)
    foreach ($lim in @($roll.Limits)) {
      $cd = if ($lvl -lt 4) { Format-WtCountdown $lim.resetsAt } else { '' }
      $segs += Seg ([string]$lim.lbl) $lim.pct $cd ($lvl -lt 3)
    }
    if (@($roll.Limits).Count -eq 0) { $segs += "$grey" + 'limit: รอ pane แรกรายงาน' + $R }
    if ($lvl -eq 0) {
      $tail = @()
      if ($roll.Cost -gt 0) { $tail += ('${0:0.00}' -f $roll.Cost) }
      $tail += "$paneCount pane"
      if ($roll.Ts) { $tail += (Format-WtAge $roll.Ts) }
      $segs += "$grey$($tail -join ' · ')$R"
    }
    $line = $segs -join $sep
    $plain = $line -replace "$e\[[0-9;]*m", ''
    if ($plain.Length -le $width -or $lvl -eq 4) { break }
  }
  if ($plain.Length -gt $width) { return $plain.Substring(0, [math]::Max(0, $width)) }
  $line
}

# CPU/RAM ทั้งเครื่องผ่าน kernel32 ตรง ๆ — ไม่ใช้ CIM (ช้าหลักร้อย ms/ครั้ง เป็นตัวกิน CPU ที่เคยวัดไว้)
# CPU = สัดส่วนเวลาไม่ idle ระหว่างสองครั้งที่เรียก ครั้งแรกคืน $null
function Initialize-WtSysProbe {
  if ('WtGrid.SysProbe' -as [type]) { return }
  Add-Type -Namespace WtGrid -Name SysProbe -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern bool GetSystemTimes(out long idle, out long kernel, out long user);
[StructLayout(LayoutKind.Sequential)] public struct MemStat {
  public uint dwLength; public uint dwMemoryLoad; public ulong ullTotalPhys; public ulong ullAvailPhys;
  public ulong ullTotalPageFile; public ulong ullAvailPageFile; public ulong ullTotalVirtual;
  public ulong ullAvailVirtual; public ulong ullAvailExtendedVirtual; }
[DllImport("kernel32.dll")] public static extern bool GlobalMemoryStatusEx(ref MemStat m);
'@
}

$script:WtSysPrev = $null
function Get-WtSysStatus {
  Initialize-WtSysProbe
  $idle = 0L; $kern = 0L; $user = 0L
  $cpu = $null
  if ([WtGrid.SysProbe]::GetSystemTimes([ref]$idle, [ref]$kern, [ref]$user)) {
    if ($script:WtSysPrev) {
      $dIdle = $idle - $script:WtSysPrev[0]
      $dTot = ($kern - $script:WtSysPrev[1]) + ($user - $script:WtSysPrev[2])   # kernel รวม idle อยู่แล้ว
      if ($dTot -gt 0) { $cpu = [math]::Round(100.0 * ($dTot - $dIdle) / $dTot) }
    }
    $script:WtSysPrev = @($idle, $kern, $user)
  }
  $m = New-Object WtGrid.SysProbe+MemStat
  $m.dwLength = [System.Runtime.InteropServices.Marshal]::SizeOf($m)
  $ram = $null; $used = $null; $total = $null
  if ([WtGrid.SysProbe]::GlobalMemoryStatusEx([ref]$m)) {
    $ram = [int]$m.dwMemoryLoad
    $total = [math]::Round($m.ullTotalPhys / 1GB)
    $used = [math]::Round(($m.ullTotalPhys - $m.ullAvailPhys) / 1GB)
  }
  @{ Cpu = $cpu; Ram = $ram; RamUsedGB = $used; RamTotalGB = $total }
}

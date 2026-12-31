# wtgrid-apply.ps1 — ทำให้กริดที่เปิดอยู่ตรงกับชุดโฟลเดอร์ที่ติ๊กใน Launcher (Launcher เรียกตัวนี้ตัวเดียว)
#   -Dirs 'D:/x|D:/y'   ชุดที่ต้องการ (path เต็ม คั่นด้วย |) สูงสุด 8 — ว่าง = ปิดกริดทั้งหมด
#                       (| ไม่ใช่ array: pwsh -File ผูก -Dirs a b เข้า array ไม่ได้, | อยู่ใน path Windows ไม่ได้)
#   -Rebuild            ปิดหน้าต่างเดิมแล้วเปิดใหม่ทั้งชุด จัดกริดสวย claude ที่เคยเปิดอยู่ต่อ session เดิม (--continue)
#   -Resume             pane ที่เปิดใหม่ก็ต่อ session เดิมด้วย (ปุ่ม "Restore ล่าสุด" ใน Launcher)
# ไม่มีกริดเปิด → เปิดหน้าต่างใหม่. มีอยู่แล้ว → ปิด pane ที่ไม่ได้ติ๊ก + ต่อ pane ที่ติ๊กเพิ่มในหน้าต่างเดิม
# (ลงช่องว่างของ pane ที่ /exit ไปก่อน แล้วค่อยแตก pane — exit หมดแล้วติ๊กใหม่ก็ยังลงหน้าต่างเดิม)
# ไม่ rebuild เองเด็ดขาด — pane ที่เหลือต้องทำงานต่อไม่สะดุด (ผู้ใช้ยืนยัน 2026-10-01) รูปกริดเพี้ยนได้
# กด "จัดใหม่" (-Rebuild) เองตอนว่าง · วาง pane ใหม่ตามโครงกริดใน state (Get-WtAddPlan ใน wtgrid-lib.ps1)
[CmdletBinding()]
param(
  [string]$Dirs = '',
  [switch]$Rebuild,
  [switch]$Resume,
  [string]$Agent = 'claude'
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'wtgrid-lib.ps1')

function Get-DirKey([string]$d) { $d.TrimEnd('\').ToLowerInvariant() }

try {
  $cfg = Get-WtConfig
  $want = @($Dirs.Split('|') | Where-Object { $_ } | ForEach-Object { (Resolve-Path -LiteralPath $_).Path.TrimEnd('\') } | Select-Object -Unique)
  if ($want.Count -gt $script:WtMaxPanes) { Die "เลือก $($want.Count) ตัว — สูงสุด $($script:WtMaxPanes)" }

  $sessions = @(Get-WtSessions)
  $vacant = @(Get-WtVacant)
  $state = Get-WtGridState
  $winName = if ($state -and $state.window) { [string]$state.window } else { '' }
  $openKeys = @($sessions | ForEach-Object { Get-DirKey $_.dir })

  # rebuild: pane ที่เปิดอยู่แล้วต่อ session เดิม (-Resume), ตัวที่เพิ่งติ๊กเปิดใหม่เฉย ๆ
  # ช่องว่างถูกปิดด้วย ไม่งั้นหน้าต่างเก่าค้างอยู่ข้างหน้าต่างใหม่
  function Invoke-Rebuild {
    foreach ($s in @($sessions) + @($vacant)) { Remove-PaneSurgical $s }
    if ($want.Count -eq 0) { Say 'ปิดกริดแล้ว'; return }
    $panes = @(foreach ($d in $want) {
        Resolve-Pane "$($d):$Agent" $cfg $Agent -Resume:($Resume -or ($openKeys -contains (Get-DirKey $d)))
      })
    $null = Open-WtGrid $panes
  }

  # โครงกริดจาก state · ช่องว่าง (pane ที่ /exit แล้ว) รับโปรแกรมใหม่ก่อนแตก pane เพิ่ม — Get-WtApplyPlan
  $tree = if ($state -and $state.PSObject.Properties['tree'] -and $state.tree) { $state.tree } else { $null }
  $holes = if ($state -and $state.PSObject.Properties['holes']) { @($state.holes) } else { @() }
  $plan = Get-WtApplyPlan $tree $sessions $vacant $want $holes
  if ($plan.NewWindow) {
    if ($want.Count -eq 0) { Say 'ไม่มีกริดเปิดอยู่ ไม่มีอะไรต้องทำ'; exit 0 }
    $panes = @(foreach ($d in $want) { Resolve-Pane "$($d):$Agent" $cfg $Agent -Resume:$Resume })
    $null = Open-WtGrid $panes
    exit 0
  }
  if ($Rebuild -or -not $winName) { Invoke-Rebuild; exit 0 }

  $toRemove = @($plan.ToRemove)
  foreach ($s in $toRemove) { Remove-PaneSurgical $s }
  $agents = @{}
  foreach ($s in $sessions) { $agents[(Get-DirKey $s.dir)] = $s.agent }
  foreach ($f in @($plan.Fills)) {
    $p = Resolve-Pane "$($f[1]):$Agent" $cfg $Agent -Resume:$Resume
    Send-WtVacantFill $f[0] $p $Resume.IsPresent
    $agents[(Get-DirKey $p.Dir)] = $p.Agent
  }
  $tree = $plan.Tree
  $holes = @($plan.Holes)
  $newPanes = @(foreach ($d in @($plan.Adds)) { Resolve-Pane "$($d):$Agent" $cfg $Agent -Resume:$Resume })
  if ($newPanes.Count -gt 0) {
    $added = Add-WtPanes $winName $tree $newPanes $holes
    $tree = $added.Tree; $holes = @($added.Holes)
  }
  foreach ($p in $newPanes) { $agents[(Get-DirKey $p.Dir)] = $p.Agent }

  # state เก็บเฉพาะ pane ที่รันโปรแกรมจริง — Restore ไม่เปิดตัวที่ exit ไปแล้วกลับมา (ช่องว่างยังอยู่ใน tree)
  $kept = @(Get-WtTreeDirs $tree | Where-Object { $agents.ContainsKey((Get-DirKey $_)) } |
      ForEach-Object { [pscustomobject]@{ Dir = $_; Agent = $agents[(Get-DirKey $_)] } })
  Save-WtGridState $kept $winName $false $tree $holes
  Say "ปิด $($toRemove.Count) · เติมช่องว่าง $(@($plan.Fills).Count) · เพิ่ม $($newPanes.Count) · เหลือ $($kept.Count) pane"
}
catch {
  Write-Host "! $($_.Exception.Message)" -ForegroundColor Red
  exit 1
}

# Status line of claude, and the numbers the Launcher shows: model, context, cost, plan limits (5h / week).
$ErrorActionPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$j = [Console]::In.ReadToEnd() | ConvertFrom-Json
if (-not $j) { exit 0 }
$ctx = [int][double]$j.context_window.used_percentage
$cost = [double]$j.cost.total_cost_usd
$lims = @()
foreach ($p in @($j.rate_limits.PSObject.Properties)) {
  if ($null -eq $p.Value.used_percentage) { continue }
  $lbl = switch ($p.Name) { 'five_hour' { '5h' } 'seven_day' { 'wk' } default { $p.Name -replace '^seven_day_', '' } }
  $lims += [pscustomobject]@{ lbl = $lbl; pct = [int][double]$p.Value.used_percentage; resetsAt = $p.Value.resets_at }
}
if ($env:WEBTERM_SESSION -and $env:WEBTERM_STATUS_DIR) {
  New-Item -ItemType Directory -Force -Path $env:WEBTERM_STATUS_DIR | Out-Null
  $snap = [pscustomobject]@{ ts = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds(); session = $env:WEBTERM_SESSION
    model = $j.model.display_name; project = (Split-Path $j.workspace.current_dir -Leaf); ctxPct = $ctx; delta = ''
    outTok = [string]$j.context_window.current_usage.output_tokens; cost = $cost; limits = $lims; transcript = $j.transcript_path }
  $f = Join-Path $env:WEBTERM_STATUS_DIR ($env:WEBTERM_SESSION + '.json')
  [IO.File]::WriteAllText("$f.$PID.tmp", ($snap | ConvertTo-Json -Compress -Depth 4), (New-Object Text.UTF8Encoding $false))
  Move-Item "$f.$PID.tmp" $f -Force
}
$line = "$($j.model.display_name) | ctx $ctx% | $" + $cost.ToString('0.00')
foreach ($l in $lims) { $line += " | $($l.lbl) $($l.pct)%" }
Write-Output $line

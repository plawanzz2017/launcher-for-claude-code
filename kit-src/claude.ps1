# claude with the skills, x commands, agents and hooks of this install. Your own ~\.claude stays as it is.
# The Launcher starts every claude through this file; run it yourself from any folder for the same setup.
$kit = $PSScriptRoot
$extra = @('--add-dir', $kit, '--settings', (Join-Path $kit 'settings.json'))
if (Test-Path (Join-Path $kit 'team.on')) { $extra += @('--agent', 'projectmanager') }
if (-not (Get-Command claude -CommandType Application -ErrorAction SilentlyContinue)) {
    $own = Join-Path $HOME '.local\bin'      # Claude Code's own installer does not add its folder to PATH
    if (Test-Path (Join-Path $own 'claude.exe')) { $env:PATH += ";$own" }
    else { 'Claude Code is not installed yet:  irm https://claude.ai/install.ps1 | iex'; return }
}
& claude @extra @args

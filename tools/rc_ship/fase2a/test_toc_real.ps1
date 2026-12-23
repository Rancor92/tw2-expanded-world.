# Runs the script's own Read-Range/Read-Toc functions (taken from hent_skonnert_2a.ps1 by AST) on real archives
# that are already in the workspace, and prints entry count, TOC end and a SHA-256 over all (name, offset, sizes, key).
param([string]$Script, [string[]]$Archives)
$ErrorActionPreference = 'Stop'
$ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
$funcs = $ast.FindAll({ $args[0] -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $true) | Where-Object { $_.Name -in 'Read-Range', 'Read-Toc' }
foreach ($f in $funcs) { . ([scriptblock]::Create($f.Extent.Text)) }
$Latin1 = [System.Text.Encoding]::GetEncoding(28591)
$sha = [System.Security.Cryptography.SHA256]::Create()
if ($Archives.Count -eq 1) { $Archives = $Archives[0].Split(",") }
foreach ($a in $Archives) {
    $t = Read-Toc $a
    $txt = ($t.Entries | ForEach-Object { "$($_.Name)|$($_.Flag)|$($_.Off)|$($_.Stored)|$($_.Size)|$($_.Key)" }) -join "`n"
    $h = ([System.BitConverter]::ToString($sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($txt)))).Replace('-', '').ToLower()
    "$a`t$($t.Entries.Count)`t$($t.TocEnd)`t$h"
}

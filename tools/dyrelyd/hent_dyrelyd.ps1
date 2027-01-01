# dyr1: RCs lyder til papegøye (PARROT_IDLE/HIT/DEATH, FLYING) og krabbe (INSECT_MOVE_2_LOOP). Leser bare RC; skriver bare i en NY mappe RCMusket_staging\dyrelyd.
param([string]$rc = '')
$ErrorActionPreference = 'Stop'
$her = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $rc) { $rc = Join-Path (Split-Path $her -Parent) "Vendetta - curse of Raven's Cry" }
$ut = Join-Path (Join-Path $her 'RCMusket_staging') 'dyrelyd'
$fs = $null
try {
    if (Test-Path -LiteralPath $ut) { throw "mappa finnes allerede: $ut" }
    $l1 = [Text.Encoding]::GetEncoding(28591)
    $linjer = [IO.File]::ReadAllLines((Join-Path $her 'dyrelyd_indeks.tsv'), $l1); $a = $linjer[0].Split("`t")
    $sti = Join-Path $rc $a[1]
    if (-not (Test-Path -LiteralPath $sti)) { throw "fant ikke $sti" }
    $fs = [IO.File]::Open($sti, 'Open', 'Read', 'Read')
    [void][IO.Directory]::CreateDirectory($ut); $n = 0
    for ($i = 1; $i -lt $linjer.Length; $i++) { $f = $linjer[$i].Split("`t"); if ($f.Length -lt 3) { continue }
        $len = [int]$f[1]; $b = New-Object byte[] $len; [void]$fs.Seek([long]$f[0], 'Begin'); $k = 0
        while ($k -lt $len) { $r = $fs.Read($b, $k, $len - $k); if ($r -le 0) { throw 'kort lesing' }; $k += $r }
        if ($l1.GetString($b, 0, 4) -ne 'OggS') { throw "$($f[2]) er ikke en ogg-fil (annen utgave av RC?)" }
        $m = Join-Path $ut ($f[2].TrimStart('\').Replace('\', '__')); [IO.File]::WriteAllBytes($m, $b); $n++ }
    Write-Host "Ferdig: $n lydfiler hentet til RCMusket_staging\dyrelyd. Ingen spillfiler er endret." -ForegroundColor Green
} catch { Write-Host "STOPP: $($_.Exception.Message)" -ForegroundColor Red } finally { if ($fs) { $fs.Dispose() } }

<#
  Fase 2b – uttrekk av RC-teksturene som skonnert-kandidaten (riggnivå 1) bruker.
  TW2-teksturen Eq_boat_sail_bump.dds gjenbrukes ved navn og hentes ikke ut.

  Leser bare. Skriver bare i en ny mappe: <TW2-mappa>\RCMusket_staging\skonnert_2b_teksturer
  - Nekter å starte hvis den mappa finnes fra før.
  - Alle filer lages med CreateNew (overskriver aldri noe).
  - Kopierer de lagrede bytene for hver oppføring uendret (.raw); dekoding skjer senere i analysen.

  Kontroller før noe kopieres:
  - RC graphics.wd: finnes, har forventet størrelse, og innholdsfortegnelsen har forventet SHA-256.
  - Manifestet har nøyaktig det forventede antallet teksturer, og hver oppføring ligger innenfor arkivet.
  - Nok ledig plass på disken (minst 2 x det som skal kopieres).

  Resultat i staging-mappa: rc\Textures\*.dds.raw, resultat_2b.tsv (SHA-256 for alt), logg_2b.txt.
  Krever Windows PowerShell 5.1 eller nyere.
#>
param(
    [string]$GameRoot = '',
    [string]$RcRoot = '',
    [string]$Manifest = '',
    [string]$StagingName = 'RCMusket_staging\skonnert_2b_teksturer',
    [int]$ExpectedCount = 37
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2
# Any unexpected error: one STOPP line and exit code 1 (and say whether the staging folder had been created).
$StageCreated = $false
trap {
    Write-Host ("STOPP: uventet feil: " + $_.Exception.Message) -ForegroundColor Red
    if ($StageCreated) { Write-Host "Staging-mappa ble laget og kan vaere ufullstendig: $Stage (ingen spillfiler er endret)" -ForegroundColor Red }
    else { Write-Host 'Ingenting er kopiert eller endret.' -ForegroundColor Red }
    exit 1
}
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($GameRoot -eq '') { $GameRoot = $ScriptDir }
if ($Manifest -eq '') { $Manifest = Join-Path $ScriptDir 'manifest_tex_2b.tsv' }

function Native([string]$s) { return $s.Replace('\', [System.IO.Path]::DirectorySeparatorChar) }
function Fail([string]$msg) { Write-Host "STOPP: $msg" -ForegroundColor Red; if (-not $StageCreated) { Write-Host 'Ingenting er kopiert eller endret.' -ForegroundColor Red }; exit 1 }

$GameRoot = [System.IO.Path]::GetFullPath($GameRoot).TrimEnd('\', '/')
if ($RcRoot -eq '') { $RcRoot = Join-Path (Split-Path $GameRoot -Parent) "Vendetta - curse of Raven's Cry" }
$RcRoot = [System.IO.Path]::GetFullPath($RcRoot).TrimEnd('\', '/')
if (-not (Test-Path -LiteralPath (Join-Path $GameRoot (Native 'WDFiles\Graphics.wd')) -PathType Leaf)) { Fail "fant ikke TW2 ($GameRoot\WDFiles\Graphics.wd)" }
if (-not (Test-Path -LiteralPath $Manifest -PathType Leaf)) { Fail "fant ikke manifestet $Manifest" }

$Stage = [System.IO.Path]::GetFullPath((Join-Path $GameRoot (Native $StagingName)))
if (-not $Stage.StartsWith($GameRoot + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) { Fail "staging-mappa ligger utenfor spillmappa" }
if (Test-Path -LiteralPath $Stage) { Fail "staging-mappa finnes allerede: $Stage (flytt eller slett den først; ingenting er gjort)" }

$Latin1 = [System.Text.Encoding]::GetEncoding(28591)
$Hasher = [System.Security.Cryptography.SHA256]::Create()   # (PowerShell variable names ignore case)
function Hex([byte[]]$b) { ([System.BitConverter]::ToString($Hasher.ComputeHash($b))).Replace('-', '').ToLower() }

function Read-Range([string]$path, [long]$off, [int]$n) {
    $fs = [System.IO.File]::Open($path, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
    try {
        [void]$fs.Seek($off, [System.IO.SeekOrigin]::Begin)
        $buf = New-Object byte[] $n; $got = 0
        while ($got -lt $n) { $chunk = $fs.Read($buf, $got, $n - $got); if ($chunk -le 0) { throw "kort lesing i $path ved $off" }; $got += $chunk }
        return , $buf
    } finally { $fs.Dispose() }
}

function Resolve-StagePath([string]$rel) {
    if ($rel -match '\.\.' -or $rel -match ':' -or $rel.StartsWith('\') -or $rel.StartsWith('/')) { throw "ugyldig navn: $rel" }
    $full = [System.IO.Path]::GetFullPath((Join-Path $Stage (Native $rel)))
    if (-not $full.StartsWith($Stage + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) { throw "sti utenfor staging: $rel" }
    return $full
}

function Write-New([string]$rel, [byte[]]$data) {
    $outPath = Resolve-StagePath $rel
    [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($outPath))
    $fs = [System.IO.File]::Open($outPath, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
    try { $fs.Write($data, 0, $data.Length) } finally { $fs.Dispose() }
    return $outPath
}

# --- manifest ---
$rcArchive = $null; $rcRows = @()
foreach ($line in [System.IO.File]::ReadAllLines($Manifest, $Latin1)) {
    if ($line -eq '' -or $line.StartsWith('#')) { continue }
    $f = $line.Split("`t")
    switch ($f[0]) {
        'RCARCHIVE'   { $rcArchive = [pscustomobject]@{ Rel = $f[1]; Size = [long]$f[2]; TocEnd = [long]$f[3]; TocSha = $f[4] } }
        'RC'          { $rcRows += [pscustomobject]@{ Name = $f[1]; Off = [long]$f[2]; Stored = [long]$f[3]; Size = [long]$f[4]; Flag = [int]$f[5]; Key = [long]$f[6] } }
        default       { Fail "ukjent linje i manifestet: $($f[0])" }
    }
}
if ($null -eq $rcArchive -or $rcRows.Count -eq 0) { Fail 'manifestet er ufullstendig' }
if ($rcRows.Count -ne $ExpectedCount) { Fail "manifestet har $($rcRows.Count) teksturer, forventet $ExpectedCount" }
foreach ($r in $rcRows) { if (-not $r.Name.StartsWith('Textures\', [System.StringComparison]::OrdinalIgnoreCase) -or -not $r.Name.EndsWith('.dds', [System.StringComparison]::OrdinalIgnoreCase)) { Fail "ikke en tekstur: $($r.Name)" } }

# --- source checks (nothing is written before all pass) ---
$rcPath = Join-Path $RcRoot (Native $rcArchive.Rel)
if (-not (Test-Path -LiteralPath $rcPath -PathType Leaf)) { Fail "fant ikke RC-arkivet $rcPath" }
$rcLen = (Get-Item -LiteralPath $rcPath).Length
if ($rcLen -ne $rcArchive.Size) { Fail "RC-arkivet har størrelse $rcLen, forventet $($rcArchive.Size)" }
$rcTocBytes = Read-Range $rcPath 0 ([int]$rcArchive.TocEnd)
$tocSha = Hex $rcTocBytes
if ($tocSha -ne $rcArchive.TocSha) { Fail "RC-arkivets innholdsfortegnelse har SHA-256 $tocSha, forventet $($rcArchive.TocSha)" }
foreach ($r in $rcRows) {
    if ($r.Stored -le 0 -or $r.Stored -gt 256MB) { Fail "urimelig størrelse for $($r.Name)" }
    if ($r.Off -lt $rcArchive.TocEnd -or ($r.Off + $r.Stored) -gt $rcArchive.Size) { Fail "oppføringen $($r.Name) ligger utenfor arkivet" }
}
[long]$need = 0; foreach ($r in $rcRows) { $need += $r.Stored }
$free = (New-Object System.IO.DriveInfo -ArgumentList ([System.IO.Path]::GetPathRoot($GameRoot))).AvailableFreeSpace
if ($free -lt 2 * $need) { Fail "for lite ledig plass: $free byte, trenger minst $(2 * $need)" }

# --- all checks passed: create the staging folder (new) ---
[void][System.IO.Directory]::CreateDirectory($Stage)
$StageCreated = $true
$log = New-Object System.Collections.Generic.List[string]
$res = New-Object System.Collections.Generic.List[string]
$res.Add("kind`tarchive`tname`toffset`tstored`tunpacked`tflag`tkey`tsha256_raw`tfile")
function Log([string]$m) { Write-Host $m; $log.Add($m) }
Log "fase 2b teksturuttrekk $(Get-Date -Format s)"
Log "TW2: $GameRoot"
Log "RC:  $RcRoot"
Log "staging: $Stage"
Log "RC graphics.wd: $rcLen bytes, innholdsfortegnelse SHA-256 $tocSha (stemmer)"

# RC entries (the table of contents was already copied in phase 2a; its SHA-256 is checked above)
$copied = 0
foreach ($r in $rcRows) {
    $b = Read-Range $rcPath $r.Off ([int]$r.Stored)
    $rel = 'rc\' + $r.Name + '.raw'
    [void](Write-New $rel $b)
    $res.Add("rc`t$($rcArchive.Rel)`t$($r.Name)`t$($r.Off)`t$($r.Stored)`t$($r.Size)`t$($r.Flag)`t$($r.Key)`t$(Hex $b)`t$rel")
    $copied++
}
Log "RC: $copied av $($rcRows.Count) oppføringer kopiert"

[long]$sum = 0; foreach ($r in $rcRows) { $sum += $r.Stored }
Log "RC: $([math]::Round($sum / 1MB, 1)) MB lagrede byte kopiert (uendret, pakket som i arkivet)"
[void](Write-New 'resultat_2b.tsv' ([System.Text.Encoding]::UTF8.GetBytes(($res -join "`r`n") + "`r`n")))
Log 'Ferdig. Ingen spillfiler er endret.'
[void](Write-New 'logg_2b.txt' ([System.Text.Encoding]::UTF8.GetBytes(($log -join "`r`n") + "`r`n")))
exit 0

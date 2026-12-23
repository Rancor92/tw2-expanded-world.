<#
  Fase 2a – uttrekk av RC-skonnerten (riggnivå 1) og TW2-båtens modell/animasjon.

  Leser bare. Skriver bare i en ny mappe: <TW2-mappa>\RCMusket_staging\skonnert_2a
  - Nekter å starte hvis den mappa finnes fra før.
  - Alle filer lages med CreateNew (overskriver aldri noe).
  - Kopierer de lagrede bytene for hver oppføring uendret (.raw); dekoding skjer senere i analysen.

  Kontroller før noe kopieres:
  - RC graphics.wd: finnes, har forventet størrelse, og innholdsfortegnelsen har forventet SHA-256.
  - TW2-arkivene: finnes og har forventet størrelse.
  - Hver RC-oppføring ligger innenfor arkivet.

  Resultat i staging-mappa: rc\..., tw2\<arkiv>\..., toc\<arkiv>.toc.bin, resultat_2a.tsv (SHA-256 for alt), logg_2a.txt.
  Krever Windows PowerShell 5.1 eller nyere.
#>
param(
    [string]$GameRoot = '',
    [string]$RcRoot = '',
    [string]$Manifest = '',
    [string]$StagingName = 'RCMusket_staging\skonnert_2a'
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
if ($Manifest -eq '') { $Manifest = Join-Path $ScriptDir 'manifest_2a.tsv' }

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

# --- table of contents of a WD archive (v3 TW2 / v4 RC): returns @{TocEnd; Entries} ---
function Read-Toc([string]$path) {
    $hdr = Read-Range $path 0 0x400
    if ($hdr[0] -ne 0x57 -or $hdr[1] -ne 0x44) { throw "ikke et WD-arkiv: $path" }
    if ($hdr[3] -eq 3) { [int]$dirPos = 0x30; [long]$dirLen = [System.BitConverter]::ToUInt32($hdr, 0x2c) }
    else {
        [int]$descLen = [System.BitConverter]::ToUInt32($hdr, 0x24)
        if ($descLen -gt 0x300) { throw "uventet arkivhode i $path" }
        [int]$sizePos = 0x28 + $descLen + 4; [int]$dirPos = $sizePos + 4; [long]$dirLen = [System.BitConverter]::ToUInt32($hdr, $sizePos)
    }
    $tocEnd = [long]$dirPos + $dirLen
    if ($tocEnd -gt 64MB) { throw "urimelig stor innholdsfortegnelse i $path" }
    $toc = Read-Range $path 0 ([int]$tocEnd)
    $ms = New-Object -TypeName System.IO.MemoryStream -ArgumentList (, $toc)
    if ($toc[$dirPos] -ne 0x78) { throw "innholdsfortegnelsen i $path er ikke zlib" }
    [void]$ms.Seek($dirPos + 2, [System.IO.SeekOrigin]::Begin)      # skip the 2-byte zlib header
    $ds = New-Object -TypeName System.IO.Compression.DeflateStream -ArgumentList $ms, ([System.IO.Compression.CompressionMode]::Decompress)
    $out = New-Object -TypeName System.IO.MemoryStream
    $ds.CopyTo($out); $ds.Dispose()
    $raw = $out.ToArray()
    [long]$count = [System.BitConverter]::ToUInt32($raw, 0); [int]$q = 4
    $list = New-Object -TypeName System.Collections.Generic.List[object]
    for ($i = 0; $i -lt $count; $i++) {
        [int]$nameLen = $raw[$q]; $q++
        $name = $Latin1.GetString($raw, $q, $nameLen); $q += $nameLen
        $fl = $raw[$q]; $q++
        $off = [System.BitConverter]::ToUInt64($raw, $q); $cs = [System.BitConverter]::ToUInt32($raw, $q + 8)
        $us = [System.BitConverter]::ToUInt32($raw, $q + 12); $key = [System.BitConverter]::ToUInt32($raw, $q + 16); $q += 20
        $list.Add([pscustomobject]@{ Name = $name; Flag = $fl; Off = [long]$off; Stored = [long]$cs; Size = [long]$us; Key = $key })
    }
    # RC (v4) archives have extra bytes after the entry list (159 B in update0.wd); TW2 (v3) end exactly. Both are fine.
    if ($q -gt $raw.Length) { throw "innholdsfortegnelsen i $path er kortere enn oppføringene" }
    return [pscustomobject]@{ TocEnd = $tocEnd; Toc = $toc; Entries = $list }
}

# --- manifest ---
$rcArchive = $null; $rcRows = @(); $tw2Archives = @(); $tw2Folder = $null; $tw2Exts = @(); $tw2Required = @()
foreach ($line in [System.IO.File]::ReadAllLines($Manifest, $Latin1)) {
    if ($line -eq '' -or $line.StartsWith('#')) { continue }
    $f = $line.Split("`t")
    switch ($f[0]) {
        'RCARCHIVE'   { $rcArchive = [pscustomobject]@{ Rel = $f[1]; Size = [long]$f[2]; TocEnd = [long]$f[3]; TocSha = $f[4] } }
        'RC'          { $rcRows += [pscustomobject]@{ Name = $f[1]; Off = [long]$f[2]; Stored = [long]$f[3]; Size = [long]$f[4]; Flag = [int]$f[5]; Key = [long]$f[6] } }
        'TW2ARCHIVE'  { $tw2Archives += [pscustomobject]@{ Rel = $f[1]; Size = [long]$f[2] } }
        'TW2FOLDER'   { $tw2Folder = $f[1]; $tw2Exts = $f[2].Split(';') }
        'TW2REQUIRED' { $tw2Required += $f[1] }
        default       { Fail "ukjent linje i manifestet: $($f[0])" }
    }
}
if ($null -eq $rcArchive -or $rcRows.Count -eq 0 -or $tw2Archives.Count -eq 0 -or $null -eq $tw2Folder) { Fail 'manifestet er ufullstendig' }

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
$tw2Paths = @()
foreach ($a in $tw2Archives) {
    $arcPath = Join-Path $GameRoot (Native $a.Rel)
    if (-not (Test-Path -LiteralPath $arcPath -PathType Leaf)) { Fail "fant ikke TW2-arkivet $arcPath" }
    $arcLen = (Get-Item -LiteralPath $arcPath).Length
    if ($arcLen -ne $a.Size) { Fail "TW2-arkivet $($a.Rel) har størrelse $arcLen, forventet $($a.Size)" }
    $tw2Paths += [pscustomobject]@{ Rel = $a.Rel; Path = $arcPath; Size = $arcLen }
}

# --- all checks passed: create the staging folder (new) ---
[void][System.IO.Directory]::CreateDirectory($Stage)
$StageCreated = $true
$log = New-Object System.Collections.Generic.List[string]
$res = New-Object System.Collections.Generic.List[string]
$res.Add("kind`tarchive`tname`toffset`tstored`tunpacked`tflag`tkey`tsha256_raw`tfile")
function Log([string]$m) { Write-Host $m; $log.Add($m) }
Log "fase 2a uttrekk $(Get-Date -Format s)"
Log "TW2: $GameRoot"
Log "RC:  $RcRoot"
Log "staging: $Stage"
Log "RC graphics.wd: $rcLen bytes, innholdsfortegnelse SHA-256 $tocSha (stemmer)"

# RC table of contents copy + entries
[void](Write-New ('toc\rc_graphics.wd.toc.bin') $rcTocBytes)
$res.Add("toc`t$($rcArchive.Rel)`t(innholdsfortegnelse)`t0`t$($rcArchive.TocEnd)`t`t`t`t$tocSha`ttoc\rc_graphics.wd.toc.bin")
$copied = 0
foreach ($r in $rcRows) {
    $b = Read-Range $rcPath $r.Off ([int]$r.Stored)
    $rel = 'rc\' + $r.Name + '.raw'
    [void](Write-New $rel $b)
    $res.Add("rc`t$($rcArchive.Rel)`t$($r.Name)`t$($r.Off)`t$($r.Stored)`t$($r.Size)`t$($r.Flag)`t$($r.Key)`t$(Hex $b)`t$rel")
    $copied++
}
Log "RC: $copied av $($rcRows.Count) oppføringer kopiert"

# TW2: table of contents of each archive + the boat folder entries
$found = @{}
foreach ($a in $tw2Paths) {
    $t = Read-Toc $a.Path
    $nm = Split-Path (Native $a.Rel) -Leaf
    [void](Write-New ('toc\' + $nm + '.toc.bin') $t.Toc)
    $th = Hex $t.Toc
    $res.Add("toc`t$($a.Rel)`t(innholdsfortegnelse, $($t.Entries.Count) oppføringer)`t0`t$($t.TocEnd)`t`t`t`t$th`ttoc\$nm.toc.bin")
    $hits = 0
    foreach ($e in $t.Entries) {
        if (-not $e.Name.StartsWith($tw2Folder, [System.StringComparison]::OrdinalIgnoreCase)) { continue }
        $ext = [System.IO.Path]::GetExtension($e.Name).ToLower()
        if ($tw2Exts -notcontains $ext) { continue }
        if ($e.Off -lt $t.TocEnd -or ($e.Off + $e.Stored) -gt $a.Size) { Fail "oppføringen $($e.Name) i $nm ligger utenfor arkivet" }
        $b = Read-Range $a.Path $e.Off ([int]$e.Stored)
        $rel = 'tw2\' + $nm + '\' + $e.Name + '.raw'
        [void](Write-New $rel $b)
        $res.Add("tw2`t$($a.Rel)`t$($e.Name)`t$($e.Off)`t$($e.Stored)`t$($e.Size)`t$($e.Flag)`t$($e.Key)`t$(Hex $b)`t$rel")
        $found[$e.Name.ToLower()] = $true; $hits++
    }
    Log "TW2 $nm`: $($t.Entries.Count) oppføringer i innholdsfortegnelsen, $hits båtfiler kopiert"
}
$miss = @($tw2Required | Where-Object { -not $found.ContainsKey($_.ToLower()) })
if ($miss.Count -gt 0) { Log "ADVARSEL: fant ikke $($miss -join ', ') i noen av TW2-arkivene" } else { Log 'TW2: begge båtfilene funnet' }

[void](Write-New 'resultat_2a.tsv' ([System.Text.Encoding]::UTF8.GetBytes(($res -join "`r`n") + "`r`n")))
Log 'Ferdig. Ingen spillfiler er endret.'
[void](Write-New 'logg_2a.txt' ([System.Text.Encoding]::UTF8.GetBytes(($log -join "`r`n") + "`r`n")))
exit 0

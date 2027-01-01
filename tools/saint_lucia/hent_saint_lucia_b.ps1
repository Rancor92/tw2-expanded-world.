# sl1b (mindre deler, 120 MB, som overføres sikrere): modeller, teksturer og partikler til Saint Lucia (RC 3_B02, 3_B02_2, 3_B03, 3_C02, 3_C03). Leser bare RC; skriver bare i en NY mappe RCMusket_staging\saint_lucia_b.
param([string]$rc = '')
$ErrorActionPreference = 'Stop'
$her = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $rc) { $rc = Join-Path (Split-Path $her -Parent) "Vendetta - curse of Raven's Cry" }
$ut = Join-Path (Join-Path $her 'RCMusket_staging') 'saint_lucia_b'
$maks = 120MB; $fs = $null; $o = $null; $del = 1
try {
    if (Test-Path -LiteralPath $ut) { throw "mappa finnes allerede: $ut" }
    $l1 = [Text.Encoding]::GetEncoding(28591); $sha = [Security.Cryptography.SHA256]::Create()
    $linjer = [IO.File]::ReadAllLines((Join-Path $her 'sl_indeks.tsv'), $l1); $a = $linjer[0].Split("`t")
    $sti = Join-Path $rc $a[1].Replace('\', [IO.Path]::DirectorySeparatorChar)
    if (-not (Test-Path -LiteralPath $sti)) { throw "fant ikke $sti" }
    $fs = [IO.File]::Open($sti, 'Open', 'Read', 'Read')
    if ($fs.Length -ne [long]$a[2]) { throw "$sti har feil stoerrelse: $($fs.Length)" }
    function Les([long]$pos, [int]$len) { $b = New-Object byte[] $len; [void]$fs.Seek($pos, 'Begin'); $n = 0
        while ($n -lt $len) { $k = $fs.Read($b, $n, $len - $n); if ($k -le 0) { throw 'kort lesing' }; $n += $k }; , $b }
    $h = Les 0 ([int]$a[3])
    if ([BitConverter]::ToString($sha.ComputeHash($h)).Replace('-', '').ToLower() -ne $a[4]) { throw "$sti er en annen utgave enn ventet" }
    $navn = @{}; $ko = New-Object Collections.Generic.Queue[string]; $sett = @{}
    for ($i = 1; $i -lt $linjer.Length; $i++) { $f = $linjer[$i].Split("`t"); if ($f.Length -lt 5) { continue }
        $k = $f[4].Substring($f[4].LastIndexOf('\') + 1).ToLower()
        if (-not $navn.ContainsKey($k)) { $navn[$k] = New-Object Collections.Generic.List[string] }
        $navn[$k].Add($linjer[$i]); if ($f[0] -eq 'START') { $ko.Enqueue($linjer[$i]) } }
    [void][IO.Directory]::CreateDirectory($ut); $o = [IO.File]::Open((Join-Path $ut 'samlet_1.bin'), 'CreateNew', 'Write', 'None')
    $r = New-Object Collections.Generic.List[string]; $mangler = @{}; $rx = New-Object Text.RegularExpressions.Regex('[A-Za-z0-9_\\/ .\-]+?\.(chv|vdf|dds|mtr|prt)', 'IgnoreCase')
    while ($ko.Count -gt 0) { $f = $ko.Dequeue().Split("`t"); if ($sett.ContainsKey($f[4])) { continue }; $sett[$f[4]] = 1
        $b = Les ([long]$f[1]) ([int]$f[2])
        if ($o.Position + $b.Length -gt $maks) { $o.Dispose(); $del++; if ($del -gt 40) { throw 'uttrekket ble stoerre enn 4,8 GB' }; $o = [IO.File]::Open((Join-Path $ut "samlet_$del.bin"), 'CreateNew', 'Write', 'None') }
        $r.Add("$del`t$($o.Position)`t$($b.Length)`t$($f[3])`t$([BitConverter]::ToString($sha.ComputeHash($b)).Replace('-', '').ToLower())`t$($f[4])"); $o.Write($b, 0, $b.Length)
        if ($f[4] -notmatch '\.(cmp|chv|vdf|mtr|prt)$') { continue }
        $ms = New-Object IO.MemoryStream(, $b); [void]$ms.Seek(2, 'Begin'); $ds = New-Object IO.Compression.DeflateStream($ms, [IO.Compression.CompressionMode]::Decompress)
        $ms2 = New-Object IO.MemoryStream; $ds.CopyTo($ms2); $t = $l1.GetString($ms2.ToArray()); $ds.Dispose()
        foreach ($m in $rx.Matches($t)) { $q = $m.Value.Replace('/', '\'); $k = $q.Substring($q.LastIndexOf('\') + 1).ToLower() -replace '^(texs[0-9]|anifilename)', ''; if ($q.IndexOf('\') -lt 0) { $q = $k }
            if ($navn.ContainsKey($k)) { foreach ($x in $navn[$k]) { $sx = $x.Split("`t")[4]; if (-not $sett.ContainsKey($sx) -and ($q.IndexOf('\') -lt 0 -or $navn[$k].Count -eq 1 -or $sx.ToLower().EndsWith($q.Trim().ToLower()))) { $ko.Enqueue($x) } } }
            else { $mangler[$k] = $f[4] } } }
    $o.Dispose(); [IO.File]::WriteAllLines((Join-Path $ut 'samlet.tsv'), $r); [IO.File]::WriteAllLines((Join-Path $ut 'mangler.txt'), [string[]]@($mangler.Keys | ForEach-Object { "$_`t$($mangler[$_])" }))
    Write-Host "Ferdig: $($r.Count) filer i $del deler hentet til RCMusket_staging\saint_lucia_b. Ingen spillfiler er endret." -ForegroundColor Green
} catch { Write-Host "STOPP: $($_.Exception.Message)" -ForegroundColor Red } finally { if ($o) { $o.Dispose() }; if ($fs) { $fs.Dispose() } }

# Henter RCs skipslyder, brann, plask og skadde skrogdeler. Leser bare RC; skriver bare i en NY mappe RCMusket_staging\skip_rc.
$ErrorActionPreference = 'Stop'
$her = Split-Path -Parent $MyInvocation.MyCommand.Path
$rc = Join-Path (Split-Path $her -Parent) "Vendetta - curse of Raven's Cry"
$ut = Join-Path $her 'RCMusket_staging\skip_rc'
$tmp = Join-Path $ut 'samlet.bin'
try {
    if (Test-Path -LiteralPath $ut) { throw "mappa finnes allerede: $ut" }
    $linjer = [IO.File]::ReadAllLines((Join-Path $her 'manifest_skip.tsv'))
    $sha = [Security.Cryptography.SHA256]::Create(); $ark = @{}
    foreach ($l in $linjer) { $f = $l.Split("`t"); if ($f[0] -ne 'ARKIV') { continue }
        $sti = Join-Path $rc $f[2]
        if (-not (Test-Path -LiteralPath $sti)) { throw "fant ikke $sti" }
        $fs = [IO.File]::Open($sti, 'Open', 'Read', 'Read'); $ark[$f[1]] = $fs
        if ($fs.Length -ne [long]$f[3]) { throw "$sti har feil stoerrelse: $($fs.Length)" }
        if ([int]$f[4] -gt 0) { $b = New-Object byte[] ([int]$f[4]); $n = 0; while ($n -lt $b.Length) { $k = $fs.Read($b, $n, $b.Length - $n); if ($k -le 0) { throw 'kort lesing' }; $n += $k }
            if ([BitConverter]::ToString($sha.ComputeHash($b)).Replace('-', '').ToLower() -ne $f[5]) { throw "$sti er en annen utgave enn ventet" } } }
    [void][IO.Directory]::CreateDirectory($ut)
    $o = [IO.File]::Open($tmp, 'CreateNew', 'Write', 'None'); $r = New-Object Collections.Generic.List[string]; $antall = 0
    foreach ($l in $linjer) { $f = $l.Split("`t"); if ($f[0] -ne 'FIL') { continue }
        $fs = $ark[$f[1]]; [void]$fs.Seek([long]$f[2], 'Begin'); $len = [int]$f[3]; $b = New-Object byte[] $len; $n = 0
        while ($n -lt $len) { $k = $fs.Read($b, $n, $len - $n); if ($k -le 0) { throw "kort lesing: $($f[7])" }; $n += $k }
        $r.Add("$($o.Position)`t$len`t$($f[4])`t$($f[5])`t$($f[6])`t$([BitConverter]::ToString($sha.ComputeHash($b)).Replace('-', '').ToLower())`t$($f[7])")
        $o.Write($b, 0, $len); $antall++ }
    $o.Dispose(); [IO.File]::WriteAllLines((Join-Path $ut 'samlet.tsv'), $r)
    Write-Host "Ferdig: $antall filer hentet til RCMusket_staging\skip_rc. Ingen spillfiler er endret." -ForegroundColor Green
} catch { Write-Host "STOPP: $($_.Exception.Message)" -ForegroundColor Red } finally { foreach ($x in $ark.Values) { $x.Dispose() }; if ($o) { $o.Dispose() } }

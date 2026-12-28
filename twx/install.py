"""Installs, updates and removes the mod in the Two Worlds II folder.

Every file the installer writes is recorded in <TW2>\\RCMusket\\install.json (path, size, SHA-256), so Uninstall
removes exactly those files and nothing else. The original game files are never changed."""
import hashlib, json, os, subprocess, sys, time
from . import wd
from .build import WD_PATH, EXE_NAME, OWN_WDS

RECORD = 'RCMusket\\install.json'
SHORTCUT = 'Two Worlds II - Expanded World.lnk'


def _p(tw2, rel):
    return os.path.join(tw2, *rel.split('\\'))


def read_record(tw2):
    try:
        return json.load(open(_p(tw2, RECORD), encoding='utf-8'))
    except (OSError, ValueError):
        return None


def other_mods(tw2):
    """Other .wd archives that also change the game: the Mods folder (besides ours) and extra archives in WDFiles."""
    out = []
    mods = os.path.join(tw2, 'WDFiles', 'Mods')
    if os.path.isdir(mods):
        out += [os.path.join('WDFiles', 'Mods', f) for f in os.listdir(mods)
                if f.lower().endswith('.wd') and ('WDFiles\\Mods\\' + f).lower() not in {w.lower() for w in OWN_WDS}]
    known = {'graphics.wd', 'levels.wd', 'physx.wd', 'startup.wd', 'editor.wd', 'language.wd'}
    wdf = os.path.join(tw2, 'WDFiles')
    if os.path.isdir(wdf):
        for f in os.listdir(wdf):
            fl = f.lower()
            if fl.endswith('.wd') and fl not in known and not fl.startswith('update') and not fl.startswith('dlc'):
                out.append(os.path.join('WDFiles', f))
    return out


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.twx-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    os.replace(tmp, path)


def install(tw2, outputs, version, log=print):
    rec = {'version': version, 'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'files': {}}
    for rel, data in outputs.items():
        path = _p(tw2, rel)
        if rel in OWN_WDS:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            wd.pack(data, path)
            data = open(path, 'rb').read()
        else:
            _write(path, data)
        rec['files'][rel] = {'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        log('  wrote ' + rel)
    old = read_record(tw2)
    if old:   # files an older version installed that this one no longer has
        for rel in set(old.get('files', {})) - set(rec['files']):
            _remove(tw2, rel, log)
    _write(_p(tw2, RECORD), json.dumps(rec, indent=1).encode('utf-8'))
    try:
        make_shortcut(tw2)
        log('  desktop shortcut: ' + SHORTCUT[:-4])
    except Exception as e:
        log('  (no desktop shortcut: %s)' % e)
    return rec


def _remove(tw2, rel, log):
    path = _p(tw2, rel)
    if os.path.exists(path):
        os.remove(path)
        log('  removed ' + rel)


def uninstall(tw2, log=print):
    rec = read_record(tw2)
    if not rec:
        log('The mod is not installed in this folder.')
        return False
    for rel in rec['files']:
        _remove(tw2, rel, log)
    _remove(tw2, RECORD, log)
    for rel in ('RCMusket\\aimlog.bin', 'RCMusket\\shotdump.bin', 'RCMusket\\duellog.bin', 'RCMusket\\objdump.txt', 'RCMusket\\filelog.txt'):
        _remove(tw2, rel, log)   # diagnostics the mod's exe may have written
    try:
        os.rmdir(_p(tw2, 'RCMusket'))
    except OSError:
        pass
    lnk = os.path.join(desktop_dir(), SHORTCUT)
    if os.path.exists(lnk):
        os.remove(lnk)
        log('  removed desktop shortcut')
    return True


def desktop_dir():
    if sys.platform == 'win32':
        try:
            out = subprocess.run(['powershell', '-NoProfile', '-Command', "[Environment]::GetFolderPath('Desktop')"],
                                 capture_output=True, text=True, timeout=20, creationflags=0x08000000)
            p = out.stdout.strip()
            if p and os.path.isdir(p):
                return p
        except Exception:
            pass
    return os.path.join(os.path.expanduser('~'), 'Desktop')


def make_shortcut(tw2):
    if sys.platform != 'win32':
        return
    lnk = os.path.join(desktop_dir(), SHORTCUT)
    exe = os.path.join(tw2, EXE_NAME)
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:TWX_LNK);"
          "$s.TargetPath=$env:TWX_EXE;$s.WorkingDirectory=$env:TWX_DIR;$s.IconLocation=$env:TWX_EXE+',0';$s.Save()")
    env = dict(os.environ, TWX_LNK=lnk, TWX_EXE=exe, TWX_DIR=tw2)
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], env=env, check=True, timeout=30, creationflags=0x08000000)


def launch(tw2):
    subprocess.Popen([os.path.join(tw2, EXE_NAME)], cwd=tw2)

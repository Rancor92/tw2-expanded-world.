"""Finds the files the installer needs inside the user's own game installs (data/sources.json: path + SHA-256).

A path can exist in several archives (base game, DLCs, updates); the copy whose hash matches is used, so a changed
game version is noticed instead of producing a broken mod. Raven's Cry sounds come from its sound bank
(sounddata/sfx.idx + sfx.idx.asncdat)."""
import os, glob, hashlib, json, struct
from . import wd


class MissingSource(Exception):
    pass


def steam_libraries():
    """All Steam library folders on this PC (Windows registry + libraryfolders.vdf)."""
    roots = []
    try:
        import winreg
        for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                          (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
            try:
                with winreg.OpenKey(hive, key) as k:
                    for name in ('SteamPath', 'InstallPath'):
                        try:
                            roots.append(winreg.QueryValueEx(k, name)[0])
                        except OSError:
                            pass
            except OSError:
                pass
    except ImportError:
        pass
    libs = []
    for r in roots:
        r = os.path.normpath(r)
        libs.append(r)
        vdf = os.path.join(r, 'steamapps', 'libraryfolders.vdf')
        if os.path.exists(vdf):
            import re
            for m in re.finditer(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='replace').read()):
                libs.append(os.path.normpath(m.group(1).replace('\\\\', '\\')))
    seen, out = set(), []
    for l in libs:
        if l.lower() not in seen:
            seen.add(l.lower()); out.append(l)
    return out


TW2_DIR = 'Two Worlds II'
RC_DIR = "Vendetta - curse of Raven's Cry"


def find_games():
    tw2 = rc = None
    for lib in steam_libraries():
        c = os.path.join(lib, 'steamapps', 'common')
        if tw2 is None and os.path.isdir(os.path.join(c, TW2_DIR, 'WDFiles')):
            tw2 = os.path.join(c, TW2_DIR)
        if rc is None and os.path.isdir(os.path.join(c, RC_DIR, 'wdfiles')):
            rc = os.path.join(c, RC_DIR)
    return tw2, rc


def check_tw2(path):
    return bool(path) and os.path.isdir(os.path.join(path, 'WDFiles'))


def check_rc(path):
    return bool(path) and os.path.isdir(os.path.join(path, 'wdfiles')) and os.path.exists(os.path.join(path, 'sounddata', 'sfx.idx'))


class GameFiles:
    def __init__(self, manifest, tw2_dir, rc_dir, log=print):
        self.m = manifest
        self.tw2, self.rc = tw2_dir, rc_dir
        self.log = log
        self._arch = {}
        self._snd = None
        k = manifest['key']
        wd.set_key_from_exe(os.path.join(tw2_dir, k['exe']), k['offset'], k['sha256'])

    def archives(self, game):
        if game not in self._arch:
            if game == 'tw2':
                files = sorted(glob.glob(os.path.join(self.tw2, 'WDFiles', '*.wd')) + glob.glob(os.path.join(self.tw2, 'WDFiles', '*.WD')))
            else:
                files = sorted(glob.glob(os.path.join(self.rc, 'wdfiles', '*.wd')))
            out = []
            for f in dict.fromkeys(files):
                try:
                    out.append(wd.Archive(f))
                except Exception as e:
                    self.log('  skipped %s (%s)' % (os.path.basename(f), e))
            self._arch[game] = out
        return self._arch[game]

    def _sound(self, path):
        if self._snd is None:
            idx = open(os.path.join(self.rc, 'sounddata', 'sfx.idx'), 'rb').read()
            nl = struct.unpack_from('<I', idx, 4)[0]
            self._snd_dat = idx[8:8 + nl].decode('latin1')
            p = 8 + nl + 1
            n = struct.unpack_from('<I', idx, p)[0]; p += 4
            ents = {}
            for _ in range(n):
                L = struct.unpack_from('<I', idx, p + 4)[0]
                name = idx[p + 8:p + 8 + L].decode('latin1'); p += 8 + L + 1
                size, off = struct.unpack_from('<II', idx, p); p += 16
                ents[name.lower()] = (off, size)
            self._snd = ents
        off, size = self._snd[path.lower()]
        with open(os.path.join(self.rc, 'sounddata', self._snd_dat), 'rb') as f:
            f.seek(off)
            return f.read(size)

    def get(self, key):
        s = self.m['files'][key]
        want = s['sha256']
        if s['game'] == 'rcsnd':
            try:
                b = self._sound(s['path'])
            except KeyError:
                raise MissingSource("%s not found in Raven's Cry's sound bank" % s['path'])
            if hashlib.sha256(b).hexdigest() != want:
                raise MissingSource("%s in Raven's Cry's sound bank is not the expected version" % s['path'])
            return b
        order = [s['game'], 'rc' if s['game'] == 'tw2' else 'tw2']
        hint = (s.get('archive') or '').lower()
        seen = False
        for game in order:
            arcs = self.archives(game)
            if hint:
                arcs = [a for a in arcs if os.path.basename(a.path).lower() == hint]
            for a in arcs:
                if a.has(s['path']):
                    seen = True
                    b = a.read(s['path'])
                    if want is None or hashlib.sha256(b).hexdigest() == want:
                        return b
        raise MissingSource('%s %s in the game archives' % (s['path'], 'has an unexpected version' if seen else 'not found'))


def load_manifest(data_dir):
    return json.load(open(os.path.join(data_dir, 'sources.json')))

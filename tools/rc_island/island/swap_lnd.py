"""Replace the sector in archive 1 (same other files): python3 swap_lnd.py IN.wd NEW.lnd OUT.wd"""
import sys
sys.path.insert(0, '/home/claude/twx')
from twx import wd
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()
a = wd.Archive(sys.argv[1]); lnd = open(sys.argv[2], 'rb').read()
files = [(n, lnd if n.lower().endswith('.lnd') else a.read(n)) for n in a.names()]
wd.pack(files, sys.argv[3]); print(len(files), 'files')

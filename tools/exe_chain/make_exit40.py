"""Utgang fra baat: helten settes 40 enheter FRAM i stedet for 50 enheter BAK. Bygger paa TwoWorlds2_RCMusket_RF14.exe.

Sporet (doc rc-skonnert-fase2b 28): begge 'gaa ut av baaten'-funksjonene (0x52c410, 0x52c490) kaller 0x5287d0 med
heltens matrise (hero+0x28). Der regnes ny posisjon = pos - 50.0 * rad1 (heltens framover-akse), via
'movss xmm0, [0xc90ca8]' (50.0) paa 0x528816. Paa skonnerten staar helten paa akterdekket, 23 enheter fra hekken, saa
50 bakover havner i sjoeen. 50.0-konstanten brukes 44 steder i exe-en og endres derfor ikke; i stedet peker
instruksjonen paa en eksisterende -40.0 i .rdata (0xc95e7c). Gjelder alle baater i spillet (ogsaa TW2s smaa).
usage: make_exit40.py <RF14 inn> <ut>"""
import struct, hashlib, sys, pefile
IN, OUT = sys.argv[1:3]
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
SITE, OLD, NEW = 0x528816, 0xc90ca8, 0xc95e7c
res = []
def check(n, ok): res.append(ok); print('PASS' if ok else 'FAIL', n)
check('inn = RF14 (7d710961...)', sha(bytes(data)).startswith('7d710961246ed0de'))
check('movss xmm0,[0xc90ca8] paa 0x528816', bytes(data[off(SITE):off(SITE) + 8]) == bytes.fromhex('f30f1005') + struct.pack('<I', OLD))
check('0xc90ca8 = 50.0', struct.unpack_from('<f', data, off(OLD))[0] == 50.0)
check('0xc95e7c = -40.0 i .rdata', struct.unpack_from('<f', data, off(NEW))[0] == -40.0 and any(s.Name.startswith(b'.rdata') and s.VirtualAddress <= NEW - IB < s.VirtualAddress + s.Misc_VirtualSize for s in pe.sections))
if not all(res): sys.exit('STOPP')
struct.pack_into('<I', data, off(SITE) + 4, NEW)
diff = [i for i in range(len(data)) if data[i] != open(IN, 'rb').read()[i]] if False else None
orig = open(IN, 'rb').read()
nd = sum(1 for a, b in zip(orig, data) if a != b)
check('kun operanden endret (<=4 byte)', 0 < nd <= 4 and len(orig) == len(data))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(data)
print('ut', OUT, sha(bytes(data)), 'endrede byte', nd)

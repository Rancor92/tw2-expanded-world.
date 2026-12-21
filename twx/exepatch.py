"""Applies data/exe_patch.bin (the mod's own code changes) to the user's TwoWorlds2_DX10.exe.
The original is checked by SHA-256 before and the result after; the original exe is never changed."""
import hashlib, struct, zlib


class ExeMismatch(Exception):
    pass


def apply(original, patch_blob):
    assert patch_blob[:4] == b'TWXZ'
    want_in, want_out = patch_blob[4:36].hex(), patch_blob[36:68].hex()
    if hashlib.sha256(original).hexdigest() != want_in:
        raise ExeMismatch('TwoWorlds2_DX10.exe is not the version this mod was made for (the current Steam version of Two Worlds II HD).')
    raw = zlib.decompress(patch_blob[68:])
    assert raw[:4] == b'TWXP'
    n = struct.unpack_from('<I', raw, 4)[0]
    p = 8
    d = bytearray(original)
    for _ in range(n):
        off, L = struct.unpack_from('<II', raw, p); p += 8
        d[off:off + L] = raw[p:p + L]; p += L
    out = bytes(d)
    if hashlib.sha256(out).hexdigest() != want_out:
        raise ExeMismatch('patched exe has an unexpected checksum')
    return out

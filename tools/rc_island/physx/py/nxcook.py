"""PhysX 2.8.3 triangle-mesh cooking by running NVIDIA's own PhysXCooking.dll (from the PhysX system software
that ships with Two Worlds II) in a CPU emulator. Output = the cooked bytes TW2's .phx files hold in VISBoxData.
    cook(vertices(n,3) float32, triangles(m,3) int) -> bytes"""
import struct, os, pefile
from unicorn import *
from unicorn.x86_const import *

DLL = os.environ.get('NXCOOKING_DLL', '/home/claude/physx/run/PhysXCooking.dll')
THUNK = 0x60000000; STACK = 0x20000000; HEAP = 0x30000000; TEB = 0x7f000000; STOP = 0x0badf000

# stdcall argument byte counts of the kernel32 functions the DLL imports
ARGS = dict(InitializeCriticalSection=4, DeleteCriticalSection=4, GetCurrentThreadId=0, InterlockedCompareExchange=12,
            EnterCriticalSection=4, LeaveCriticalSection=4, CloseHandle=4, InterlockedIncrement=4, Sleep=4,
            QueryPerformanceCounter=4, TlsSetValue=8, SetEndOfFile=4, GetStringTypeW=16, GetStringTypeA=20,
            LCMapStringW=24, LCMapStringA=24, HeapAlloc=12, GetLastError=0, HeapFree=12, HeapReAlloc=16,
            GetCommandLineA=0, GetVersionExA=4, GetProcessHeap=0, TerminateProcess=8, GetCurrentProcess=0,
            UnhandledExceptionFilter=4, SetUnhandledExceptionFilter=4, IsDebuggerPresent=0, VirtualFree=12,
            VirtualAlloc=16, HeapDestroy=4, HeapCreate=12, GetProcAddress=8, GetModuleHandleA=4, ExitProcess=4,
            WriteFile=20, GetStdHandle=4, GetModuleFileNameA=12, HeapSize=12, TlsGetValue=4, TlsAlloc=0, TlsFree=4,
            SetLastError=4, InterlockedDecrement=4, RaiseException=16, RtlUnwind=16, SetHandleCount=4,
            GetFileType=4, GetStartupInfoA=4, SetFilePointer=16, WideCharToMultiByte=32, GetConsoleCP=0,
            GetConsoleMode=8, MultiByteToWideChar=24, ReadFile=20, FreeEnvironmentStringsA=4,
            GetEnvironmentStrings=0, FreeEnvironmentStringsW=4, GetEnvironmentStringsW=0, GetTickCount=0,
            GetCurrentProcessId=0, GetSystemTimeAsFileTime=4, LoadLibraryA=4, GetCPInfo=8, GetACP=0, GetOEMCP=0,
            IsValidCodePage=4, GetLocaleInfoA=16, SetStdHandle=8, FlushFileBuffers=4, CreateFileA=28,
            WriteConsoleA=20, GetConsoleOutputCP=0, WriteConsoleW=20)


WSOCK = dict(WSAStartup=8, WSACleanup=0, closesocket=4, connect=12, socket=12, send=16, recv=16, inet_addr=4,
             htons=4, htonl=4, ntohs=4, ntohl=4, gethostbyname=4, ioctlsocket=12, select=20, setsockopt=20,
             WSAGetLastError=0, bind=12, listen=8, accept=12, shutdown=8, getsockopt=20, inet_ntoa=4)


class Cooker:
    def __init__(self):
        pe = pefile.PE(DLL)
        self.base = pe.OPTIONAL_HEADER.ImageBase
        img = pe.get_memory_mapped_image()
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_32)
        mu.mem_map(self.base, (len(img) + 0xfff) & ~0xfff); mu.mem_write(self.base, img)
        mu.mem_map(THUNK, 0x10000); self.imp = {}; k = 0
        for e in pe.DIRECTORY_ENTRY_IMPORT:
            for i in e.imports:
                a = THUNK + k * 16; k += 1
                self.imp[a] = (e.dll.decode(), (i.name or b'#%d' % i.ordinal).decode())
                mu.mem_write(i.address, struct.pack('<I', a))
        self.exports = {e.name.decode(): self.base + e.address for e in pe.DIRECTORY_ENTRY_EXPORT.symbols if e.name}
        self.entry = self.base + pe.OPTIONAL_HEADER.AddressOfEntryPoint
        mu.mem_map(STACK, 0x800000); mu.mem_map(HEAP, 0x20000000); self.heap = HEAP + 0x1000; self.sizes = {}
        mu.mem_map(TEB, 0x10000); mu.mem_write(TEB, struct.pack('<I', 0xffffffff)); mu.mem_write(TEB + 0x18, struct.pack('<I', TEB))
        mu.mem_map(STOP, 0x1000)
        self.misc = self.alloc(0x1000)            # strings etc.
        mu.mem_write(self.misc, b'cook.exe\0')
        self.tls = {}; self.last = 0
        self._gdt()
        mu.hook_add(UC_HOOK_CODE, self._code, begin=THUNK, end=THUNK + 0x10000)
        self.callbacks = {}
        self._call(self.entry, [self.base, 1, 0])          # DllMain(PROCESS_ATTACH): CRT start-up
        self._call(self.exports['NxInitCooking'], [0, 0])
        # the DLL frees what one cooking run allocates; our heap never reuses freed memory, so each run starts
        # from the same mark (after a warm-up run, so lazily created globals are below the mark)
        self.cook([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]], _warm=True)
        self.mark = self.heap

    def _gdt(self):
        mu = self.mu; gdt = 0x7f010000; mu.mem_map(gdt, 0x1000)
        def desc(base, limit, access, flags):
            return struct.pack('<HHBBBB', limit & 0xffff, base & 0xffff, (base >> 16) & 0xff, access,
                               ((limit >> 16) & 0xf) | (flags << 4), (base >> 24) & 0xff)
        mu.mem_write(gdt + 8, desc(0, 0xfffff, 0x9a, 0xc)); mu.mem_write(gdt + 16, desc(0, 0xfffff, 0x92, 0xc))
        mu.mem_write(gdt + 24, desc(TEB, 0xfff, 0x92, 0x4)); mu.mem_write(gdt + 32, desc(0, 0xfffff, 0x96, 0xc))
        mu.reg_write(UC_X86_REG_GDTR, (0, gdt, 0x1000, 0))
        mu.reg_write(UC_X86_REG_FS, 24); mu.reg_write(UC_X86_REG_DS, 16); mu.reg_write(UC_X86_REG_ES, 16); mu.reg_write(UC_X86_REG_SS, 32)

    def alloc(self, n, zero=True):
        a = (self.heap + 15) & ~15; n = max(n, 16)
        self.heap = a + n; self.sizes[a] = n
        if zero: self.mu.mem_write(a, b'\0' * n)
        return a

    def u32(self, a): return struct.unpack('<I', self.mu.mem_read(a, 4))[0]

    def _ret(self, val, pop):
        mu = self.mu; esp = mu.reg_read(UC_X86_REG_ESP); r = self.u32(esp)
        mu.reg_write(UC_X86_REG_EAX, val & 0xffffffff); mu.reg_write(UC_X86_REG_ESP, esp + 4 + pop); mu.reg_write(UC_X86_REG_EIP, r)

    def _code(self, mu, addr, size, ud):
        if addr in self.callbacks:
            return self.callbacks[addr]()
        if addr not in self.imp:
            return
        dll, n = self.imp[addr]
        esp = mu.reg_read(UC_X86_REG_ESP); a = [self.u32(esp + 4 + 4 * i) for i in range(8)]
        r = 0
        if n in ('HeapAlloc',):
            r = self.alloc(a[2], zero=bool(a[1] & 8))
        elif n == 'HeapReAlloc':
            old = a[2]; r = self.alloc(a[3]); osz = self.sizes.get(old, 0)
            if osz: mu.mem_write(r, bytes(mu.mem_read(old, min(osz, a[3]))))
        elif n == 'HeapSize': r = self.sizes.get(a[2], 0)
        elif n == 'VirtualAlloc': r = self.alloc(a[1])
        elif n in ('HeapCreate', 'GetProcessHeap'): r = 0x00ab0000
        elif n in ('HeapFree', 'VirtualFree', 'HeapDestroy', 'CloseHandle', 'SetEndOfFile', 'FlushFileBuffers',
                   'SetStdHandle', 'TlsFree', 'IsValidCodePage', 'QueryPerformanceCounter', 'FreeEnvironmentStringsA',
                   'FreeEnvironmentStringsW', 'GetConsoleMode'):
            r = 1
        elif n == 'TlsAlloc': r = len(self.tls); self.tls[r] = 0
        elif n == 'TlsGetValue': r = self.tls.get(a[0], 0)
        elif n == 'TlsSetValue': self.tls[a[0]] = a[1]; r = 1
        elif n == 'GetLastError': r = self.last
        elif n == 'SetLastError': self.last = a[0]
        elif n in ('GetCurrentThreadId', 'GetCurrentProcessId'): r = 0x100
        elif n == 'InterlockedIncrement': v = (self.u32(a[0]) + 1) & 0xffffffff; mu.mem_write(a[0], struct.pack('<I', v)); r = v
        elif n == 'InterlockedDecrement': v = (self.u32(a[0]) - 1) & 0xffffffff; mu.mem_write(a[0], struct.pack('<I', v)); r = v
        elif n == 'InterlockedCompareExchange':
            r = self.u32(a[0])
            if r == a[2]: mu.mem_write(a[0], struct.pack('<I', a[1]))
        elif n == 'GetVersionExA':
            mu.mem_write(a[0] + 4, struct.pack('<IIII', 5, 1, 2600, 2)); r = 1
        elif n in ('GetCommandLineA', 'GetEnvironmentStrings', 'GetEnvironmentStringsW'):
            r = self.misc + 0x100; mu.mem_write(r, b'\0\0\0\0')
        elif n == 'GetStartupInfoA': mu.mem_write(a[0], struct.pack('<I', 68) + b'\0' * 64)
        elif n == 'GetModuleHandleA': r = self.base if a[0] == 0 else 0x7a000000
        elif n == 'GetModuleFileNameA': mu.mem_write(a[1], b'cook.exe\0'); r = 8
        elif n in ('GetStdHandle',): r = 0x10 + (a[0] & 0xff)
        elif n == 'GetFileType': r = 2
        elif n == 'SetHandleCount': r = a[0]
        elif n in ('GetACP', 'GetOEMCP', 'GetConsoleCP', 'GetConsoleOutputCP'): r = 1252
        elif n == 'GetCPInfo': mu.mem_write(a[1], struct.pack('<I', 1) + b'?\0' + b'\0' * 12); r = 1
        elif n == 'GetSystemTimeAsFileTime': mu.mem_write(a[0], b'\0' * 8)
        elif n == 'GetTickCount': r = 1000
        elif n in ('WriteFile', 'WriteConsoleA'):
            print('[dll]', bytes(mu.mem_read(a[1], min(a[2], 400))).decode('latin1', 'replace')); r = 1
            if a[3]: mu.mem_write(a[3], struct.pack('<I', a[2]))
        elif n == 'WideCharToMultiByte':
            src, cnt, dst, cap = a[2], a[3], a[4], a[5]
            if cnt == 0xffffffff:
                cnt = 0
                while self.mu.mem_read(src + 2 * cnt, 2) != b'\0\0': cnt += 1
                cnt += 1
            data = bytes(self.mu.mem_read(src, 2 * cnt)).decode('utf-16le', 'replace').encode('latin1', 'replace')
            if cap: mu.mem_write(dst, data[:cap])
            r = len(data) if not cap else min(len(data), cap)
        elif n == 'MultiByteToWideChar':
            src, cnt, dst, cap = a[2], a[3], a[4], a[5]
            if cnt == 0xffffffff:
                cnt = 0
                while self.mu.mem_read(src + cnt, 1) != b'\0': cnt += 1
                cnt += 1
            data = bytes(self.mu.mem_read(src, cnt)).decode('latin1').encode('utf-16le')
            if cap: mu.mem_write(dst, data[:2 * cap])
            r = len(data) // 2 if not cap else min(len(data) // 2, cap)
        elif n in ('GetProcAddress', 'LoadLibraryA', 'IsDebuggerPresent', 'SetUnhandledExceptionFilter',
                   'InitializeCriticalSection', 'DeleteCriticalSection', 'EnterCriticalSection', 'LeaveCriticalSection',
                   'Sleep', 'GetLocaleInfoA', 'LCMapStringA', 'LCMapStringW',
                   'GetStringTypeA', 'GetStringTypeW'):
            r = 0
        elif dll.upper().startswith('WSOCK32'):
            # no network: the debugger connection simply fails
            r = {'WSAStartup': 10091, 'socket': 0xffffffff, 'connect': 0xffffffff, 'inet_addr': 0xffffffff}.get(n, 0)
            self._ret(r, WSOCK.get(n, 0)); return
        else:
            raise RuntimeError('unhandled import %s!%s' % (dll, n))
        pop = ARGS.get(n, 0) if dll.upper().startswith('KERNEL32') else 0
        self._ret(r, pop)

    def _call(self, fn, args, ecx=0, limit=2_000_000_000):
        mu = self.mu; esp = STACK + 0x7f0000
        for a in reversed(args):
            esp -= 4; mu.mem_write(esp, struct.pack('<I', a))
        esp -= 4; mu.mem_write(esp, struct.pack('<I', STOP))
        mu.reg_write(UC_X86_REG_ESP, esp); mu.reg_write(UC_X86_REG_ECX, ecx)
        mu.emu_start(fn, STOP, count=limit)
        return mu.reg_read(UC_X86_REG_EAX)

    def _stream(self):
        """An NxStream whose store* methods append to self.out (thiscall, callee pops)."""
        mu = self.mu
        names = ['dtor', 'readByte', 'readWord', 'readDword', 'readFloat', 'readDouble', 'readBuffer',
                 'storeByte', 'storeWord', 'storeDword', 'storeFloat', 'storeDouble', 'storeBuffer']
        vt = self.alloc(4 * len(names)); obj = self.alloc(16); mu.mem_write(obj, struct.pack('<I', vt))
        stubs = self.alloc(16 * len(names))
        def mk(name):
            def f():
                esp = mu.reg_read(UC_X86_REG_ESP); arg = lambda i: self.u32(esp + 4 + 4 * i)
                if name == 'storeByte': self.out += bytes([arg(0) & 0xff]); self._ret(obj, 4)
                elif name == 'storeWord': self.out += struct.pack('<H', arg(0) & 0xffff); self._ret(obj, 4)
                elif name in ('storeDword', 'storeFloat'): self.out += struct.pack('<I', arg(0)); self._ret(obj, 4)
                elif name == 'storeDouble': self.out += bytes(mu.mem_read(esp + 4, 8)); self._ret(obj, 8)
                elif name == 'storeBuffer': self.out += bytes(mu.mem_read(arg(0), arg(1))); self._ret(obj, 8)
                elif name == 'dtor': self._ret(0, 4)
                else: raise RuntimeError('stream read ' + name)
            return f
        for i, n in enumerate(names):
            a = stubs + 16 * i; mu.mem_write(vt + 4 * i, struct.pack('<I', a)); self.callbacks[a] = mk(n)
        self.mu.hook_add(UC_HOOK_CODE, self._code, begin=stubs, end=stubs + 16 * len(names))
        return obj

    def cook(self, verts, tris, flags=0, _warm=False):
        import numpy as np
        if not _warm: self.heap = self.mark
        V = np.ascontiguousarray(verts, '<f4').reshape(-1, 3); F = np.ascontiguousarray(tris, '<u4').reshape(-1, 3)
        mark = self.heap
        pv = self.alloc(V.nbytes); self.mu.mem_write(pv, V.tobytes())
        pt = self.alloc(F.nbytes); self.mu.mem_write(pt, F.tobytes())
        desc = self.alloc(64)
        self.mu.mem_write(desc, struct.pack('<IIIIIII II If I f', len(V), len(F), 12, 12, pv, pt, flags,
                                            0, 0, 0xff, 0.0, 0, 0.001))
        if not hasattr(self, 'stream'): self.stream = self._stream()
        self.out = bytearray()
        ok = self._call(self.exports['NxCookTriangleMesh'], [desc, self.stream])
        if not ok or not self.out: raise RuntimeError('cooking failed')
        return bytes(self.out)

"""Runs a game exe's own level-file reader in an emulator and logs every read from the file:
offset, size, and the return address of the read call (which identifies the field)."""
import struct, sys, pefile
from unicorn import *
from unicorn.x86_const import *

class Emu:
    def __init__(self, exe, hooks):
        pe = pefile.PE(exe, fast_load=True)
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT']])
        self.base = pe.OPTIONAL_HEADER.ImageBase
        img = pe.get_memory_mapped_image()
        size = (len(img) + 0xfff) & ~0xfff
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_32)
        mu.mem_map(self.base, size)
        mu.mem_write(self.base, img)
        # imports -> thunks
        self.thunk = 0x10000000; self.imp = {}
        mu.mem_map(self.thunk, 0x100000)
        k = 0
        for entry in pe.DIRECTORY_ENTRY_IMPORT:
            for i in entry.imports:
                a = self.thunk + k * 16; k += 1
                name = (i.name or b'ord%d' % i.ordinal).decode()
                self.imp[a] = name
                mu.mem_write(i.address, struct.pack('<I', a))
                mu.mem_write(a, b'\xc3')
        # stack, heap, TEB
        mu.mem_map(0x20000000, 0x400000)          # stack
        mu.mem_map(0x30000000, 0x10000000)        # heap
        self.heap = 0x30000000
        mu.mem_map(0x7f000000, 0x10000)           # TEB
        mu.mem_write(0x7f000000, struct.pack('<I', 0xffffffff))
        self._gdt()
        mu.reg_write(UC_X86_REG_ESP, 0x20380000)
        self.hooks = hooks
        self.calls = {}
        mu.hook_add(UC_HOOK_CODE, self._code)
        mu.hook_add(UC_HOOK_MEM_UNMAPPED, self._bad)
        self.stop = 0x0badf00d
        mu.mem_map(self.stop & ~0xfff, 0x1000)

    def _gdt(self):
        mu = self.mu
        gdt = 0x7f010000; mu.mem_map(gdt, 0x1000)
        def desc(base, limit, access, flags):
            return struct.pack('<HHBBBB', limit & 0xffff, base & 0xffff, (base >> 16) & 0xff, access,
                               ((limit >> 16) & 0xf) | (flags << 4), (base >> 24) & 0xff)
        mu.mem_write(gdt + 8 * 1, desc(0, 0xfffff, 0x9a, 0xc))   # code
        mu.mem_write(gdt + 8 * 2, desc(0, 0xfffff, 0x92, 0xc))   # data
        mu.mem_write(gdt + 8 * 3, desc(0x7f000000, 0xfff, 0x92, 0x4))  # fs
        mu.mem_write(gdt + 8 * 4, desc(0, 0xfffff, 0x96, 0xc))   # stack (ring0 data)
        mu.reg_write(UC_X86_REG_GDTR, (0, gdt, 0x1000, 0))
        mu.reg_write(UC_X86_REG_FS, 3 * 8)
        mu.reg_write(UC_X86_REG_DS, 2 * 8)
        mu.reg_write(UC_X86_REG_ES, 2 * 8)
        mu.reg_write(UC_X86_REG_SS, 4 * 8)

    def alloc(self, n):
        a = (self.heap + 15) & ~15
        self.heap = a + max(n, 16)
        self.mu.mem_write(a, b'\0' * max(n, 16))
        return a

    def u32(self, a): return struct.unpack('<I', self.mu.mem_read(a, 4))[0]
    def arg(self, i): return self.u32(self.mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i)
    def ret(self, val=0, pop=0):
        mu = self.mu
        esp = mu.reg_read(UC_X86_REG_ESP)
        r = self.u32(esp)
        mu.reg_write(UC_X86_REG_EAX, val & 0xffffffff)
        mu.reg_write(UC_X86_REG_ESP, esp + 4 + pop)
        mu.reg_write(UC_X86_REG_EIP, r)

    def _code(self, mu, addr, size, ud):
        if addr in self.hooks:
            self.hooks[addr](self)
        elif addr in self.imp:
            n = self.imp[addr]
            raise RuntimeError('import called: %s from %x' % (n, self.u32(mu.reg_read(UC_X86_REG_ESP))))

    def _bad(self, mu, access, addr, size, value, ud):
        print('BAD mem access %x at eip %x' % (addr, mu.reg_read(UC_X86_REG_EIP)))
        return False

    def call(self, fn, args, ecx=0, limit=50_000_000):
        mu = self.mu
        esp = 0x20380000
        for a in reversed(args):
            esp -= 4; mu.mem_write(esp, struct.pack('<I', a))
        esp -= 4; mu.mem_write(esp, struct.pack('<I', self.stop))
        mu.reg_write(UC_X86_REG_ESP, esp)
        mu.reg_write(UC_X86_REG_ECX, ecx)
        mu.emu_start(fn, self.stop, count=limit)
        return mu.reg_read(UC_X86_REG_EAX)

"""
TJCTF 2026 — rev/remoose
Static solver: trace the putchar / printf chain across flag* functions.

The provided `chall` file is a corrupted ELF — every NULL byte (0x00) has
been replaced with SPACE (0x20), and the magic byte at offset 3 changed
from 'F' (0x46) to 'K' (0x4B), turning ELF -> ELK (the "racing moose" pun).

We don't actually need to repair the binary to run it: capstone happily
disassembles the .text section because none of the in-section 0x20 bytes
are part of opcodes we care about — the call/putchar pattern is intact.
"""

from capstone import Cs, CS_ARCH_X86, CS_MODE_64

data = open("chall", "rb").read()
md = Cs(CS_ARCH_X86, CS_MODE_64)

# Symbol addresses (from `nm chall_fixed`)
SYMS = {
    "main":  0x1145,
    "flag3": 0x115a,
    "flag":  0x117f,
    "flag1": 0x11c9,
    "flag4": 0x11ee,
    "flag2": 0x1229,
}
PUTCHAR_PLT = 0x1030
PRINTF_PLT  = 0x1040

# rodata strings (terminator 0x20 because of the corruption)
def cstr(off):
    out = bytearray()
    while data[off] not in (0x00, 0x20):
        out.append(data[off]); off += 1
    return out.decode()

def trace(name):
    addr = SYMS[name]
    # walk instructions until ret
    last_edi = last_esi = None
    out = []
    code = data[addr:addr + 0x200]
    for ins in md.disasm(code, addr):
        m, op = ins.mnemonic, ins.op_str
        if m == "ret": break
        if m == "mov" and op.startswith("edi,"):
            # immediates are sign-extended with 0x20 padding — mask low byte
            last_edi = int(op.split(",")[1].strip(), 0) & 0xff
        elif m == "mov" and op.startswith("esi,"):
            last_esi = int(op.split(",")[1].strip(), 0) & 0xff
        elif m == "call":
            target = int(op, 0) & 0xffff   # mask out the 0x20-extension
            if target == PUTCHAR_PLT:
                out.append(("putchar", chr(last_edi)))
            elif target == PRINTF_PLT:
                # find the lea preceding — already encoded in last fmt
                fmt = cstr(_last_fmt[0])
                out.append(("printf", fmt, chr(last_esi) if last_esi else None))
            elif target in (SYMS[n] for n in SYMS):
                next_name = [n for n,a in SYMS.items() if a == target][0]
                out.append(("call", next_name))
        elif m == "lea" and op.startswith("rdi,"):
            # rip+disp -> rodata offset; mask high junk
            disp_str = op.split("+")[1].rstrip("]").strip()
            disp = int(disp_str, 0) & 0xffff
            _last_fmt[0] = ins.address + ins.size + disp
    return out

_last_fmt = [0]
chain = ["flag", "flag1", "flag2", "flag3", "flag4"]
flag_str = ""
for fn in chain:
    for ev in trace(fn):
        if ev[0] == "putchar":
            flag_str += ev[1]
        elif ev[0] == "printf":
            fmt, arg = ev[1], ev[2]
            if "%c" in fmt and arg:
                flag_str += fmt.replace("%c", arg).replace("\r", "")
            else:
                flag_str += fmt

print("Flag:", flag_str)

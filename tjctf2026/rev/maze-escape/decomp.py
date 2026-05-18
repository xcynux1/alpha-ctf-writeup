#!/usr/bin/env python3
# Ghidra headless script: decompile main() and dump to text
# Run via: analyzeHeadless /tmp/proj proj -import maze-escape -postScript decomp.py
import os

def run():
    fm = currentProgram.getFunctionManager()
    funcs = list(fm.getFunctions(True))
    print("Total functions: %d" % len(funcs))
    from ghidra.app.decompiler import DecompInterface
    from ghidra.util.task import ConsoleTaskMonitor
    decomp = DecompInterface()
    decomp.openProgram(currentProgram)
    out = []
    for f in funcs:
        if f.isExternal() or f.isThunk():
            continue
        addr = f.getEntryPoint().getOffset()
        name = f.getName()
        res = decomp.decompileFunction(f, 120, ConsoleTaskMonitor())
        if res.decompileCompleted():
            code = res.getDecompiledFunction().getC()
            out.append("// === FUNC 0x%x (%s) ===\n%s\n" % (addr, name, code))
    open("/work/decompiled.c", "w").write("\n".join(out))
    print("Wrote /work/decompiled.c, %d functions" % len(out))

run()

#!/usr/bin/env python3
"""Use angr to symbolically execute and find an accepting input.

The binary reads input via fgets, validates "tjctf{...}" format with [a-z0-9_]
inner, then runs 11 rounds of hashing comparing against breadcrumb files.

Strategy: try various inner lengths and let angr search for path to "accepted".
"""
import angr, claripy, sys, time
import logging
logging.getLogger('angr').setLevel(logging.ERROR)

BINARY = './maze-escape'
INNER_LEN = int(sys.argv[1]) if len(sys.argv) > 1 else 11

print(f'Loading binary, trying inner length = {INNER_LEN}')
proj = angr.Project(BINARY, auto_load_libs=False)

# String addresses:
# 0x3040 accepted, 0x3049 rejected
# We want to reach the puts call at 0x2167 (prints accepted)
ACCEPTED_ADDR = 0x2167
REJECTED_ADDR = 0x217d

# Build symbolic stdin: "tjctf{XXXX...}" + newline
charset = b'abcdefghijklmnopqrstuvwxyz0123456789_'
sym_chars = [claripy.BVS(f'c{i}', 8) for i in range(INNER_LEN)]
flag_bv = claripy.Concat(claripy.BVV(b'tjctf{'), *sym_chars, claripy.BVV(b'}\n'))

state = proj.factory.full_init_state(
    args=[BINARY],
    stdin=flag_bv,
    add_options={angr.options.LAZY_SOLVES}
)
# Constrain chars to charset
for sc in sym_chars:
    state.solver.add(claripy.Or(*[sc == c for c in charset]))

base = proj.loader.main_object.mapped_base
print(f'  base={hex(base)}, ACCEPTED_ADDR mapped={hex(base + ACCEPTED_ADDR)}')

simgr = proj.factory.simgr(state)
print('  exploring...')
t0 = time.time()
simgr.explore(find=base + ACCEPTED_ADDR, avoid=[base + REJECTED_ADDR], num_find=1)
elapsed = time.time() - t0
print(f'  done in {elapsed:.1f}s, found={len(simgr.found)} deadended={len(simgr.deadended)}')

if simgr.found:
    s = simgr.found[0]
    flag = s.posix.dumps(0)
    print(f'\nFLAG INPUT: {flag!r}')

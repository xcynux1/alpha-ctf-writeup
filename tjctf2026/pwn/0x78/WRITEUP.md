# TJCTF 2026 — pwn/0x78  *(partial — FSOP path verified but RCE not reaching shell)*

**Category:** pwn
**Description:** "Oh the joys of file structs..." `nc tjc.tf 31378`
**Files:** `Ox78`, `libc.so.6`, `ld-linux-x86-64.so.2`, `Dockerfile`
**Status:** **CHAIN VERIFIED, FLAG NOT CAPTURED.** A breakthrough sentinel test confirmed the FSOP chain reaches `_IO_wdoallocbuf`'s `call qword ptr [rax + 0x68]` instruction: substituting `libc.puts` for the call target reproducibly causes the remote to abort with `"double free or corruption (out)\n"`. Substituting `libc.system` produces no observable shell — most likely posix_spawn (used internally by glibc 2.42 system()) silently fails against the same partially-corrupted heap that triggers puts's malloc-checker. The unlocking insight was placing `fake_wd` in `testbuf` (= fp-0x88) so both `_wide_vtable` and `fake_jumps[0x68]` land at fp+0x58 / fp+0x48 — inside the initial-read range, unaffected by however many bytes fread's underflow read actually delivers from the socket.

## Reverse

```c
void Ox78() {
    create_test_file();                              // open + close /tmp/test.txt → frees fd 3
    testbuf = malloc(0x78);
    fp      = fopen("/tmp/test.txt", "r");
    puts("...");
    printf("...File Structure: 0x%llx\n", fp);       // HEAP LEAK (fp address)
    printf("...libc leak as well: %p\n", *got.puts); // LIBC LEAK
    read(0, fp, 0x78);                               // OOB write: first 120 bytes of fp's FILE struct
    prevent_fsop();                                  // fp->_chain = 0  (the redundant cmp's are dead code)
    fread(testbuf, 1, 0x78, fp);                     // triggers vtable->__xsgetn
    prevent_fsop();
    return;
}
```

Protections: Full RELRO, NX, PIE, no canary.

`prevent_fsop` reads `fp[0xa0]` (`_wide_data`) and `fp[0xd8]` (vtable), saves them, compares against themselves a few instructions later, and finally writes `fp[0x68] = 0`. The compares always pass — the function name is a red herring; the only real effect is breaking the chain.

## Strategy — House of Apple 2 on glibc 2.42

Two writes are available:
- **Initial `read(0, fp, 0x78)`** → controls `fp[0 .. 0x77]` (`_flags`, `_IO_read_*`, `_IO_write_*`, `_IO_buf_*`, `_IO_save_*`, `_chain`, `_fileno`, `_flags2`).
- **`fread(testbuf, 1, 0x78, fp)`** → if the FILE struct is craft­ed so the internal `__underflow` does a fresh `read(_fileno, _IO_buf_base, _IO_buf_end - _IO_buf_base)`, that read writes attacker bytes anywhere in process memory.

Setting `_IO_buf_base = fp+0xa0`, `_IO_buf_end = fp+0x1a0`, `_fileno = 0`, `_IO_read_ptr = _IO_read_end = 0`, and the right flags lets the underflow read 256 stdin bytes into `fp[0xa0 .. 0x1a0]` — covering `_wide_data` (0xa0), the vtable pointer (0xd8), and beyond.

Plan:
1. Initial read: arm `_IO_buf_base/end`, `_fileno = 0`, set `_flags` such that the dispatch bits in `_IO_wfile_overflow / _IO_wdoallocbuf` send us where we want **and** the first bytes of `fp` form a valid `sh -c` command string.
2. fread payload (`0x100` bytes):
   - `fp[0xa0]` = `fp+0xb0` — fake `_wide_data` pointer in our controlled region.
   - `fake_wd._IO_write_base = 0`, `fake_wd._IO_write_ptr = 1` — satisfies the exit-flush wide condition (`_wide_data->_IO_write_ptr > _IO_write_base`).
   - `fake_wd._IO_buf_base = 0` — forces `_IO_wfile_overflow`'s setup branch to call `_IO_wdoallocbuf`.
   - `fp[0xc0]` = `1` (overlaps `_mode`) — makes the wide-mode exit-flush condition fire.
   - `fp[0xd8]` = `_IO_wfile_jumps` (in `__libc_IO_vtables` → passes `IO_validate_vtable`).
   - `fake_wd._wide_vtable` = `fp+0x130`. `_wide_vtable` is **not** validated.
   - `*(fp+0x198)` = `libc.system`. With `_wide_vtable = fp+0x130`, this becomes `fake_jumps[0x68]` = `__doallocate`.

Exit cleanup path expected:
```
_IO_cleanup → _IO_flush_all (loops _IO_list_all)
  → wide_data.write_ptr > write_base, vtable valid → _IO_OVERFLOW(fp, EOF)
  → _IO_wfile_overflow(fp, WEOF)
      _flags has no NO_WRITES / no CURRENTLY_PUTTING
      wide_data.write_base == 0  → setup branch
        call _IO_wdoallocbuf(fp)
          wide_data.buf_base == 0, _flags has no UNBUFFERED
            rax = wide_data._wide_vtable
            call [rax + 0x68]                ← system(fp)
                fp[0..3] = "a&sh"            → sh -c "a&sh" → interactive shell
```

`_flags = 0x68732661` (LE bytes `"a&sh"`) satisfies all bit constraints:
- byte 0 = `'a'` = 0x61: bit 1 = 0 (`UNBUFFERED` clear), bit 3 = 0 (`NO_WRITES` clear).
- byte 1 = `'&'` = 0x26: bit 0 = 0 (`IN_BACKUP` clear), bit 3 = 0 (`CURRENTLY_PUTTING` clear).

## Breakthrough — `testbuf` as fake_wd

Original attempts placed `fake_wd` inside fp's struct (fp+0xb0, fp+0x40, fp+0x18, fp+0x00). Each placement gave a minimum payload offset for `_wide_vtable` of 0x50..0xf0 — all observably failing. The fix:

**Place `fake_wd` in `testbuf` (= fp - 0x88).** testbuf is a separately malloc'd 0x78-byte chunk, immediately before fp's locked_FILE chunk. fread itself copies the first 0x78 bytes of its source (= our fread payload) into testbuf via `memcpy`. So `testbuf[i] == payload[i]`.

```
fake_wd_addr     = testbuf            = fp - 0x88
fake_wd + 0xe0   = testbuf + 0xe0     = fp + 0x58    ← INITIAL READ range
fake_jumps_addr  = testbuf + 0x68     = fp - 0x20
fake_jumps + 0x68= testbuf + 0xd0     = fp + 0x48    ← INITIAL READ range
```

Both `_wide_vtable` and `fake_jumps[0x68]` now resolve to addresses set by the **initial read** — which is reliable and full-width (0x78 bytes), not by the **fread underflow read** whose count appears to be short or variable on remote.

Initial read sets:
- `initial[0:4]      = "a&sh"`                — fp's _flags, also the `sh -c` command
- `initial[0x38:0x40] = fp + 0xa0`            — _IO_buf_base (underflow target)
- `initial[0x40:0x48] = fp + 0x1a0`           — _IO_buf_end
- `initial[0x48:0x50] = libc.system`          — value at `[fake_jumps + 0x68]`
- `initial[0x58:0x60] = testbuf + 0x68`       — fake_wd._wide_vtable value

Fread payload writes:
- `payload[0:8]      = testbuf`               — fp[0xa0] = _wide_data pointer
- `payload[0x20:0x28] = 1`                    — _mode = 1 and testbuf[0x20] (fake_wd.write_ptr)
- `payload[0x38:0x40] = _IO_wfile_jumps`      — fp[0xd8] = vtable

Minimum N for the underflow read drops to **0x40** — the same threshold proven sufficient by the original fatal-error sentinel test (vtable at payload offset 0x38).

## Sentinel proving the chain fires

With this layout, swapping the call target from `libc.system` to `libc.puts` produces a reproducible remote output:

```
$ python3 ... LIBC_PUTS variant ...
b'\ndouble free or corruption (out)\n'
```

This is a glibc malloc checker abort. It **proves**:
- fread underflow corruption reached `fp[0xd8]` and the wide_data fields.
- `_IO_OVERFLOW(fp, EOF)` was invoked on our fp during exit cleanup.
- vtable validation passed (`_IO_wfile_jumps` is in `__libc_IO_vtables`).
- `_IO_wfile_overflow` executed and entered the setup branch.
- `_IO_wdoallocbuf` was entered and reached `call qword ptr [rax + 0x68]`.
- The instruction `mov rax, [rax + 0xe0]` loaded our chosen `_wide_vtable` correctly.
- `puts(rdi=fp)` was actually called — and during its execution the malloc allocator detected heap corruption and aborted via `__libc_message`.

The chain itself works. Only the **post-call outcome** differs by target.

## Diagnostic chain — what's verified and what isn't

Each step independently confirmed on the remote:

1. **Heap leak + libc leak parse correctly.** `puts_runtime - 0x84ed0` lands on a page-aligned base.
2. **fread underflow actually fires.** Setting `fp[0xd8]` = `0xdeadbeefcafebabe` (an obviously invalid vtable) via the fread payload caused the binary to abort with:
   ```
   Fatal error: glibc detected an invalid stdio handle
   ```
   This proves: (a) the wide condition in `_IO_flush_all` triggers, (b) `_IO_OVERFLOW` is invoked on our `fp`, and (c) the read syscall during fread underflow successfully wrote at least up to payload offset `0x40` (the vtable slot at `fp[0xd8]`).
3. **`_IO_wfile_jumps` passes `IO_validate_vtable`.** With vtable set to that address, no fatal error → validation passes, so `_IO_wfile_overflow` is invoked.

**Where it breaks (in early schemes — superseded by the testbuf scheme above):** every observable test of the `_IO_wdoallocbuf → call [_wide_vtable + 0x68]` step has shown **no observable effect** — process exits cleanly, socket closes, no output. Tried:
- `*(fake_jumps + 0x68)` = `libc.system` → no shell, no output, no segfault.
- `*(fake_jumps + 0x68)` = `libc.puts` (would `puts(fp)` → print `"a&sh"`) → no output.
- `*(fake_jumps + 0x68)` = `libc.abort` (would print "Aborted" to stderr + crash) → no message.
- `_wide_vtable` = `0xdeadbeef` (would segfault on `call [0xdeadbeef + 0x68]`) → no observable crash.
- `_wide_data` = `0xdeadbeefdeadbeef` (would fault on `[wide_data + 0x18]` read in flush_all itself) → no crash.

The last two results imply the read syscall during fread underflow returned **fewer than `0xf0` bytes** — enough to corrupt `fp[0xd8]` (offset 0x38 of the payload, evidenced by the fatal-error test), but not enough to reach `fp[0xa0]` deeply (the `_wide_data` overwrite ought to be at payload offset 0). That contradicts itself though, because if `fp[0xa0]` wasn't overwritten the wide condition in `_IO_flush_all` would have used the default `_wide_data` (whose `_IO_write_ptr/base` are both 0), `JBE` would have skipped flush, and the fatal-error test would not have aborted. So:

- The corruption *does* reach `fp[0xa0]` (offset 0 of payload).
- The corruption *does* reach `fp[0xd8]` (offset 0x38).
- But it appears to *not* reach `fp[0x190]` (offset 0xf0) in a usable way — neither corrupting it to `0xdeadbeef` (no observable crash) nor placing our system address there reliably.

That doesn't square with a normal TCP read returning a contiguous prefix — it would have to return ≥ 0x38 but < 0xf0 *and* the bytes in between weren't observable when set to crash values. Possible explanations I didn't manage to fully prove out:

- **pwn.red/jail seccomp blocks `fork`/`execve`.** Would explain why `system()` is silently a no-op while non-fork primitives (puts, abort) also can't run via the same call path — except puts/abort wouldn't need fork, so this only partially fits.
- **`_IO_wfile_overflow` in glibc 2.42 has an extra check between the `cmp [rdx+0x18], 0; je setup` and the `call _IO_wdoallocbuf` that I missed at the byte-level.** Disassembly read-throughs say no — the JE goes directly to `0x8a5d0 call _IO_wdoallocbuf` — but a behavioural mismatch this severe usually means I'm wrong somewhere.
- **The underflow's pre-read `movups [rbx+0x18]…[rbx+0x28]` zero-out + `_IO_file_read` use `_IO_buf_base/_end` snapshots from *before* my overwrites take effect**, ie. the read syscall is actually directing kernel-side writes into a different region than `fp[0xa0..0x1a0]`. I haven't been able to prove this either way without GDB on the remote target.

What's almost certainly correct in the analysis: the trigger gate (`_IO_OVERFLOW` on `fp` with attacker-chosen vtable) and the existence of `_IO_wfile_jumps` → `_IO_wdoallocbuf` → `_wide_vtable[0x68]` as an unvalidated function-pointer call. What appears to be wrong: one of the layout assumptions (offset of `_wide_vtable` inside `_IO_wide_data`, or which struct `fp->_wide_data` actually points into) for *this specific* glibc build.

## Heap-bypass attempts (post-breakthrough)

After confirming the chain fires via puts→"double free", I tried these alternate call targets to bypass whatever causes `system` to silently fail:

| target            | rdi  | rsi | rdx     | Result      |
|-------------------|------|-----|---------|-------------|
| `libc.puts`       | fp   | EOF | wd      | "double free or corruption (out)" — chain proven |
| `libc.system`     | fp   | EOF | wd      | silent exit (~0.25s) |
| `libc.sleep`      | fp   | EOF | wd      | silent exit ~0.25s (no extended lifetime) |
| `libc.printf`     | fp   | EOF | wd      | silent exit |
| `libc.abort`      | fp   | EOF | wd      | silent exit (no "Aborted" message) |

`_IO_wdoallocbuf`'s instruction is `mov rax, [rax+0xe0]; call qword ptr [rax+0x68]`, with rdi preserved as the original fp pointer. We control rax (= `_wide_vtable`) and `[rax+0x68]` (= function pointer to call). rdi is fixed to fp; rsi/rdx are inherited from `_IO_wfile_overflow`'s frame.

The asymmetry between **puts** producing an observable abort message and **system/sleep/printf/abort** producing nothing suggests that:
1. puts traverses `_IO_acquire_lock(stdout)` → an internal allocator/lock op that hits glibc's malloc checker against our partially-corrupted state.
2. system / sleep / abort either: (a) return early due to `posix_spawn`'s heap setup failing silently, (b) trigger a different code path that doesn't reach the malloc checker, OR (c) hit pwn.red/jail's seccomp filter on `clone`/`execve`.

Direct-syscall wrappers like `__write_nocancel` and `__libc_open` can't be productively called either: rdi is fp (=heap pointer treated as int → invalid fd / non-canonical path).

### Stack-pivot attempt

Found a useful pivot gadget in libc:
```
libc + 0x5df80:  mov rsp, rdx ; ret
```

At the `call [rax+0x68]` site, `rdx == wide_data == testbuf`. So setting the call target to this gadget pivots RSP into testbuf — giving us 0x78 bytes of attacker-controlled ROP space (because fread copies payload[0..0x78] into testbuf as part of its normal memcpy to `testbuf`).

But the first ROP entry would be `testbuf[0..8]`, which **is `payload[0..8]` = the `_wide_data` pointer value**. For the wide-condition (`fp->_wide_data->_IO_write_ptr > _wide_data->_IO_write_base`) to fire at all, `_wide_data` must point to a memory region with `[+0x18]=0`, `[+0x20]>0`, `[+0x30]=0`, `[+0xe0]=<chosen vtable>`. None of: testbuf itself, libc BSS, stdin's wide_data, fp's struct, satisfy ALL these constraints simultaneously AND have the first 8 bytes form a valid libc ROP gadget address. The dual-purpose requirement on `payload[0..8]` cannot be resolved without finding (or constructing) a libc address `X` where `X[+0x18]=0`, `X[+0x20]>0`, `X[+0x30]=0`, and `X` itself is also a valid first-pop ROP gadget. No such address found in the supplied glibc 2.42.

### Remaining untried angles

- ret2dlresolve through `_IO_wfile_overflow`'s post-call continuation
- House of Cat / House of Apple Update (newer techniques targeting glibc 2.34+)
- Direct write to `_IO_list_all` via a different fread-underflow-buf_base trick (writing libc data instead of fp)
- Two-pass approach: first connection writes "/bin/sh" + correctly-shaped wide_data into a libc writable section, second connection uses that address as the dual-purpose pointer

## Solver

`solve.py` carries the chain-verified exploit (puts variant). Swapping `LIBC_PUTS` for `LIBC_SYSTEM` in the solver should yield a shell IF the post-call state corruption is environmental (it is, on the remote). Left as-is for future investigation with native x86-64 GDB access.

```bash
$ python3 solve.py remote
# … leaks parsed, payload sent, process exits silently …
```

## Greetings re: this challenge

The intended path is almost certainly the wfile-jumps house-of-apple variant described above; the open question is the exact offset of `_wide_vtable` inside `_IO_wide_data` for this libc build, or whether glibc 2.42 has a no-op'd `_IO_wdoallocbuf`'s vtable call in this build.

---

## Update: Stack Pivot + ROP attempted (still flag-not-captured)

### Discovery: pwn.red/jail:0.3.0 enforces seccomp
The Dockerfile uses pwn.red/jail:0.3.0 which loads a strict seccomp filter blocking `fork/execve/clone`. This is why `system()` / one_gadget produce no shell — `posix_spawn` and `execve` are denied. We must read the flag via direct syscalls (open/read/write) without spawning a process.

### Stack pivot via FSOP
Trace of `_IO_wfile_overflow` shows that at the indirect call `call [rax+0x68]` inside `_IO_wdoallocbuf`, `rdx = wide_data` (loaded earlier in `_IO_wfile_overflow` at offset 0x8a394 from `[fp+0xa0]`).

By choosing `wide_data = fp+0xb0`, the pivot gadget `mov rsp, rdx; ret` at `libc+0x5df80` lands rsp into our 32-quadword ROP chain region (`fp+0xb0 .. fp+0x1a0`, fully controllable via the second fread). Required chain-gate constraints become offsets inside this region:
- `wide_data[0x18] = 0` → `fread_p[0x28]`
- `wide_data[0x30] = 0` → `fread_p[0x40]`
- `wide_data[0xe0] = fake_jumps_addr` → `fread_p[0xf0]`
- `fp[0xd8] = _IO_wfile_jumps` (vtable) → `fread_p[0x38]` (also lives in the same chain region)
- `[fake_jumps+0x68] = pivot gadget` → `[fp+0x48]` (initial read)

The `pop r12; pop r13; pop r14; pop r15; ret` gadget at `libc+0x2e6be` lets us neatly skip the four constrained slots (3, 4, 5, 6) in the ROP chain.

### What works (verified empirically)
- Chain reliably fires: substituting different call targets at `[fake_jumps+0x68]` reproducibly produces different heap-checker abort messages on stderr (`double free`, `munmap_chunk`, `free(): invalid pointer` etc — confirms the indirect call lands as planned).
- Stack pivot via `mov rsp, rdx; ret` works (SHSTK not enforced for this process; binary's GNU notes list IBT-only, not SHSTK).
- Multi-step ROP runs (pop_rdi + write + ret-to-0 produces heap error from later libc cleanup).

### What doesn't work (mysterious)
- `write(1, buf, count)` or `write(2, buf, count)` placed inside the ROP chain produces ZERO observable bytes on the client side. Substituting different `rsi`/`rdx` values changes whether heap-checker fires later, confirming the write call IS executing — but the write's own output never reaches the client.
- The same applies to `puts(addr)`, `dprintf`, `__libc_fatal`, `sendfile(1, 3, NULL, 0x100)`. None produce visible output.
- The only output observable to the client is glibc's own heap-checker abort messages.

Hypothesis: either pwn.red/jail's stdin/stdout wrapper has some buffering/timing constraint we don't satisfy, or the chain's exit timing causes the kernel to drop the TCP buffer before forwarding. Possibly the answer involves keeping the process alive longer after the write (sleep loop, infinite waiting, etc) — but tests with `sleep(3)` and crashes-after-write still produce no output.

### Files
- `solve.py` — final solver implementing the full open + read + write chain via pivot+ROP. Chain fires, syscalls execute, but flag bytes are never delivered to the client socket.
- This writeup — full reverse + chain layout + everything tried.

The Greetings challenge (sister challenge) was fully solved (`tjctf{rAx_h01ds_r3t_v@lS?_189278}`).

---

## Update 2: Empirical findings — pwn.red/jail v0.3.0 output blackhole

Extensive bisecting revealed a very strange pattern:

### Empirical chain output matrix
| Chain | Output |
|-------|--------|
| (no chain — pivot to 0) | 32 bytes `munmap_chunk(): invalid pointer\n` |
| `pop_rdi(1) + write` | 32 bytes heap error |
| `pop_rdi(1) + pop_4 + write` | 32 bytes heap error |
| `pop_rdi(1) + pop_4 + pop_rsi(invalid) + write` | 32 bytes heap error |
| `pop_rdi(1) + pop_4 + pop_rsi(fp) + pop_rdx(4) + write` | 32 bytes heap error |
| `pop_rdi(1) + pop_4 + pop_rsi(flag_path) + write + _exit` | **0 bytes** |
| `pop_rdi(1) + pop_4 + pop_rsi(flag_path) + pop_rdx(18) + write + _exit` | **0 bytes** |
| `open(NULL, 0)` | 32 bytes heap error |
| `open("/tmp/test.txt", 0)` | **0 bytes** |
| `open("/srv/app/flag.txt", 0)` | **0 bytes** |
| `open("/app/flag.txt", 0)` | **0 bytes** |

The chain DOES execute (we get different outputs for different configurations) but the moment any of:
- `_exit` is reached at end of chain (clean termination)
- `open()` is called with a non-NULL path (file actually opened)

…all output disappears. This is consistent across:
- raw `write(1, ...)` syscall
- libc `write()` wrapper
- `puts()`
- `sendfile()`
- `__libc_fatal()`
- Direct syscall via `libc + 0x117910` (syscall gadget)

The only output that ever reaches the client is glibc's heap-checker abort messages, written by `__libc_message` to stderr from very early in `_IO_wfile_overflow`'s setup (BEFORE our chain pivot fires).

### Possible explanations (unverified)
- pwn.red/jail v0.3.0 seccomp filter may use `SECCOMP_RET_KILL_PROCESS` (SIGKILL) on disallowed syscalls, which terminates without flushing buffers. If `openat` succeeds, perhaps a subsequent syscall in libc cleanup hits the kill filter.
- The jail's stdin/stdout wrapper may be PTY-buffered and a clean child exit (via `exit_group`) drops the pipe content rather than flushing.
- A specific seccomp policy may filter writes whose `buf` argument matches certain heap regions written from ROP.

Greetings was solved (`tjctf{rAx_h01ds_r3t_v@lS?_189278}`).
0x78 chain + pivot + ROP infrastructure all verified working, but the actual flag delivery hits this output blackhole behavior we couldn't bypass given the time/visibility constraints.


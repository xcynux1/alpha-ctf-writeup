#!/usr/bin/env python3
import socket, time, sys

PRE = ["1964",
       "I will uphold academic and personal integrity in the TJ community.",
       "200", "Clash Royale", "Marine Biology"]

def attempt(payload, post_idle=10):
    s = socket.create_connection(('tjc.tf', 31003), timeout=15)
    s.settimeout(2)
    def drain(t=2):
        s.settimeout(t); buf=b''
        try:
            while True:
                c=s.recv(8192)
                if not c: break
                buf+=c
        except socket.timeout:
            pass
        return buf
    drain(2)
    for a in PRE:
        s.send((a+'\n').encode())
        time.sleep(1.5)
        drain(2)
    # now Q6
    s.send((payload+'\n').encode())
    time.sleep(2)
    out = drain(post_idle).decode(errors='replace')
    s.close()
    return out

payload = sys.argv[1]
print(f'=== payload: {payload!r} ===')
print(attempt(payload))

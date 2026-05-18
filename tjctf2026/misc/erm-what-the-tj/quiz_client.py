#!/usr/bin/env python3
"""Stateful quiz client: connect, send a list of answers, dump everything."""
import socket, time, sys

HOST, PORT = 'tjc.tf', 31003

def run(answers, post_idle=8):
    s = socket.create_connection((HOST, PORT), timeout=15)
    transcript = []

    def drain(t=3):
        s.settimeout(t); buf=b''
        try:
            while True:
                c=s.recv(8192)
                if not c: break
                buf+=c
        except socket.timeout:
            pass
        return buf

    # initial
    transcript.append(('<<<', drain(3)))
    for a in answers:
        s.send((a + '\n').encode())
        transcript.append(('>>>', a.encode()))
        time.sleep(0.5)
        transcript.append(('<<<', drain(post_idle)))
    s.close()
    for d, data in transcript:
        text = data.decode(errors='replace') if isinstance(data, bytes) else data
        print(d, repr(text) if d == '>>>' else text)

if __name__ == '__main__':
    ans = sys.argv[1:]
    run(ans)

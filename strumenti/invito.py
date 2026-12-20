#!/usr/bin/env python3
"""Impronta di un codice d'invito, nella forma che build.py mette nella pagina. Il codice non viene scritto in nessun file.
uso: python3 invito.py impronta 'il codice'  > invito.json      (stampa sale, impronta e numero di passaggi)
     python3 invito.py nuovo                                     (propone un codice nuovo, pronunciabile, e lo stampa una volta)"""
import sys, os, json, hmac, hashlib, base64, secrets
N = 600000
clean = lambda c: ''.join(ch for ch in c.lower() if ch.isascii() and ch.isalnum())
b64u = lambda b: base64.urlsafe_b64encode(b).decode().rstrip('=')
def part(master, info): return b64u(hmac.new(hmac.new(bytes(32), master, hashlib.sha256).digest(), info.encode() + b'\x01', hashlib.sha256).digest())
def verifier(code, salt=None, n=N):
    salt = salt or os.urandom(16); master = hashlib.pbkdf2_hmac('sha256', clean(code).encode(), salt, n, 32)
    return {'s': base64.b64encode(salt).decode(), 'h': part(master, 'tracker invite gate v1'), 'n': n}
def nuovo():
    syl = [c + v for c in 'bdfglmnprstvz' for v in 'aeiou']; w = lambda: ''.join(secrets.choice(syl) for _ in range(3))
    return '%s-%s-%02d' % (w(), w(), secrets.randbelow(100))
if __name__ == '__main__':
    if sys.argv[1:2] == ['nuovo']: print(nuovo())
    elif sys.argv[1:2] == ['impronta'] and len(sys.argv) == 3: print(json.dumps(verifier(sys.argv[2])))
    else: sys.exit(__doc__)

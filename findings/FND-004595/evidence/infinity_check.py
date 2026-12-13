#!/usr/bin/env python3
"""Standard library only. Plain-integer P-521 Schnorr verification as doc/p2mr-pqc.md of shrincsnet/bitcoin-dev states it,
and a check that r = 0, s = e under the generator key gives R = s*G - e*P = the point at infinity, which must be rejected."""
import hashlib
p=2**521-1
b=0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
n=0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
Gx=0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
Gy=0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
G=(Gx,Gy)
def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    if P[0]==Q[0]:
        if (P[1]+Q[1])%p==0: return None
        l=(3*P[0]*P[0]-3)*pow(2*P[1],-1,p)%p
    else: l=(Q[1]-P[1])*pow(Q[0]-P[0],-1,p)%p
    x=(l*l-P[0]-Q[0])%p; return (x,(l*(P[0]-x)-P[1])%p)
def mul(k,P):
    R=None
    while k:
        if k&1: R=add(R,P)
        P=add(P,P); k>>=1
    return R
def lift_x(x):
    if x>=p: return None
    c=(x*x*x-3*x+b)%p; y=pow(c,(p+1)//4,p)
    if y*y%p!=c: return None
    return (x,y if y%2==0 else p-y)
def th(tag,x):
    t=hashlib.sha512(tag).digest(); return hashlib.sha512(t+t+x).digest()
def verify(pk,msg,sig):
    if len(pk)!=66 or len(sig)!=132: return False
    P=lift_x(int.from_bytes(pk,'big'))
    r=int.from_bytes(sig[:66],'big'); s=int.from_bytes(sig[66:],'big')
    if P is None or r>=p or s>=n: return False
    e=int.from_bytes(th(b'P521Schnorr/challenge',sig[:66]+pk+msg),'big')
    R=add(mul(s,G),mul((n-e)%n,P))
    return R is not None and R[1]%2==0 and R[0]==r
    P=mul(d,G)
    if P[1]%2: d=n-d
    R=mul(k,G)
    if R[1]%2: k=n-k
    pk=P[0].to_bytes(66,'big'); rb=R[0].to_bytes(66,'big')
    e=int.from_bytes(th(b'P521Schnorr/challenge',rb+pk+msg),'big')
    return pk, rb+((k+e*d)%n).to_bytes(66,'big')

if __name__ == "__main__":
    gx = Gx.to_bytes(66, "big")
    P = lift_x(Gx)
    r = bytes(66)
    print("lift_x(Gx) == G:", P == (Gx, Gy), "; Gy even:", Gy % 2 == 0)
    for msg in (b"", b"message", bytes([0x42]) * 32):
        t = hashlib.sha512(b"P521Schnorr/challenge").digest()
        e = int.from_bytes(hashlib.sha512(t + t + r + gx + msg).digest(), "big")
        R = add(mul(e, G), mul((n - e) % n, P))
        label = msg[:8].hex() or "(empty)"
        print("message %s: e < n: %s; R is the point at infinity: %s; verify: %s"
              % (label, e < n, R is None, verify(gx, msg, r + e.to_bytes(66, "big"))))

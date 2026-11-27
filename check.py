#!/usr/bin/env python3
"""Exact rational finite checks; not a theorem prover."""
import argparse, hashlib, json
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
ROOT=Path(__file__).resolve().parent

def source_check(path):
    m=json.loads((ROOT/'sources/manifest.json').read_text())
    data=Path(path).read_bytes()
    if len(data)!=m['bytes'] or hashlib.sha256(data).hexdigest()!=m['sha256']:
        raise ValueError('Source identity mismatch')

def plv_squared(xs,ys):
    # Exact quarter-turn phasors encoded as integer pairs.
    roots=((1,0),(0,1),(-1,0),(0,-1))
    if len(xs)!=len(ys) or not xs: raise ValueError('nonempty equal lengths required')
    a,b=map(sum,zip(*(roots[(x-y)%4] for x,y in zip(xs,ys))))
    return Q(a*a+b*b,len(xs)**2)

def checks():
    # RLT-TI-001a A-03: assertions carry every check; refuse to report PASS without them.
    if not __debug__: raise RuntimeError('assertions disabled (python -O); finite checks not executed')
    h=m=(0,0,0,0); e=(0,1,2,3)
    assert tuple(plv_squared(x,y) for x,y in [(h,m),(h,e),(m,e)])==(1,0,0)
    assert 2*1-1*0==2
    for a,b in product(range(5),repeat=2):
        if a+b>4: continue
        w=(Q(a,4),Q(b,4),Q(4-a-b,4))
        for p in product([Q(i,4) for i in range(5)],repeat=3):
            assert 0<=sum(x*y for x,y in zip(w,p))<=1
    for x,y in product(range(4),repeat=2):
        assert plv_squared(tuple(range(4)),tuple(i+x for i in range(4)))==1
        assert plv_squared(tuple(i+x for i in range(4)),tuple(i+y for i in range(4)))==1
    for s,c in product([Q(i,4) for i in range(5)],repeat=2):
        assert (s-c>0)==(s>c)
    assert 1-Q(1,2)>0 and not 2<=1
    assert Q(10+30,2)==20 and 20 not in (10,30)
    for a,b,c in product(range(5),repeat=3):
        assert (min(a,b)-c>0)==(c<a and c<b)
    for h,b,u,v in product(range(-2,3),repeat=4):
        if u==v: continue
        y,z=h+b*u,h+b*v
        bhat=Q(z-y,v-u)
        assert bhat==b and y-bhat*u==h
        for e1,e2 in product([-1,0,1],repeat=2):
            assert abs(Q(z+e2-y-e1,v-u)-b)<=Q(2,abs(v-u))
    print('PASS: finite exact checks TI-02,03,04,05,09,12,13,14; no kernel verification')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--source'); args=p.parse_args()
    if not __debug__: raise SystemExit('Do not use python -O')
    if args.source: source_check(args.source); print('PASS: source SHA-256 and size')
    checks()

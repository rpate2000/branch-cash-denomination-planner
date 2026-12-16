"""Deterministic synthetic requests; no customer or branch data."""
import numpy as np, json, argparse
from pathlib import Path
SEED=171221
def batch(day):
    r=np.random.default_rng(SEED+day)
    b=np.repeat(np.arange(100),180)
    slot=np.tile(np.arange(180),100)
    region=b//25
    season=min(day//91,3)
    denom=((r.integers(0,100,b.size)+3*region+6*season)%100>=55).astype(int)+((r.integers(0,100,b.size)+slot//12)%100>=75).astype(int)
    priority=(r.integers(0,100,b.size)<(16+3*region+2*season)).astype(int)
    notes=np.minimum(20,1+r.poisson(2+region*.6+season*.5+priority*1.5+(slot>119)*1.2))
    return b,slot,region,season,denom,priority,notes

def run(write=False):
    count=0; cash=0; units=0; demo=[]; audited=0
    for day in range(365):
        b,s,r,q,d,t,notes=batch(day)
        assert np.unique(b*180+s).size==len(b)
        assert (notes>0).all()
        v=(d*2+t); key=b*6+v
        g=np.bincount(key,weights=notes,minlength=600).astype(int).reshape(100,3,2)
        alt=np.zeros((100,3,2),dtype=int)
        np.add.at(alt,(b,d,t),notes)
        assert np.array_equal(g,alt)
        assert np.bincount(key,minlength=600).sum()==len(notes)
        count+=len(b); units+=notes.sum(); cash+=np.dot(notes,np.array([10,20,50])[d])
        for branch in range(100):
            for denomination in range(3):
                regular,critical=map(int,g[branch,denomination])
                stock=92+22*denomination+4*(branch%9)+3*(day%11)-5*q
                for reserve in (0,20,45):
                    buffer=min(stock,reserve)
                    f=min(regular,stock-buffer)
                    c=min(critical,stock-f)
                    backfill=min(regular-f,stock-f-c)
                    end=stock-f-c-backfill
                    assert f+c+backfill+end==stock
                    assert f+backfill<=regular and c<=critical and min(end,f,c,backfill)>=0
                    audited+=1
                if day%7==0 and branch%5==0:
                    demo.append([r[branch*180].item(),q,denomination,regular,critical,stock,day,branch])
    assert count==6_570_000
    out=dict(seed=SEED,requests=int(count),requested_notes=int(units),requested_value=int(cash),policy_conservation_checks=audited,demo_groups=len(demo))
    if write:
        Path('audit.json').write_text(json.dumps(out,indent=2)+'\n')
        Path('data.js').write_text('globalThis.GROUPS='+json.dumps(demo,separators=(',',':'))+';\n')
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true')
    print(json.dumps(run(p.parse_args().write)))

"""pair agreement for chosen positions. args: A:pos B:pos ... pos = now|index in sv_ file. prints strength and feet to move A onto B."""
from nbr import *
def P(t):
    n,o=t.split(':'); b=dict(layer(key(n)),pb=False,k=None)
    return dict(b,a=json.load(open(f'sv_{n}.json'))[int(o)]) if o!='now' else b
for x in sys.argv[1:]:
    a,b=x.split('-'); z=zed(P(a),P(b)); print(f"{x:16s}",'none' if not z else ' '.join(f"{k} {v[0]:>4}/{v[3]:<4} at E{v[1]*3.28:+.0f} N{v[2]*3.28:+.0f} ft;" for k,v in z.items()),flush=True)

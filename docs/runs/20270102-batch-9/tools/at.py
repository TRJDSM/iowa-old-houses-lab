"""at.py n : at the chosen position, how far does each witness say the page is off? no fitting"""
from reg1 import *
for n in sys.argv[1:]:
    r=run(n,wide=False,start=json.load(open(f'r1_{n}.json'))['a'],check=True); G=r['G']; print('##',n)
    for s in sorted({w['src'] for w in G}):
        q=np.array([[w['E'],w['N']] for w in G if w['src']==s])*3.28; print(f'   {s:20s} {len(q)} windows, median E {np.median(q[:,0]):+.0f} N {np.median(q[:,1]):+.0f}',' '.join('(%+.0f,%+.0f)'%tuple(v) for v in q[:12]))

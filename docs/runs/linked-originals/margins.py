"""Prepare linked 47 display without editing source coordinates."""
import sys
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'university-overlap'))
from north import *
from shapely.geometry import Point
def poly(pts,h=2817):return (np.array(pts)/[2400,h]).tolist()
def dump(p,o):p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def build():
    spec=read('composition.json')
    A=ImagePlane(a['47'])
    B=ImagePlane(spec['main']['a'])
    I=ImagePlane(spec['inset']['a'])
    # Break in the blank apron. Keep the hydrant and circled number.
    edge=[[157,2691],[210,2691],[210,2677],[794,2677],[794,2700],[851,2700],[851,2677],[1419,2677],[1419,2693],[1488,2693],[1488,2708],[1556,2708]]
    west=[[25,1759],[144,1759],[144,1708],[190,1708],[190,1650],[394,1650],[394,1759],[567,1759]]
    # Follow the approved street center join to meet the main drawing.
    main=poly([[672,29],[2356,29],[2356,2783],[1556,2783]]+edge[::-1]+[[157,1890],[25,1890],[25,1782],[672,1782]])
    inset=poly([[25,580],[435,580],[435,664],[567,664]]+west[::-1])
    W=A.uv(I.xy(poly(west)))*[2400,2811]
    E=A.uv(B.xy(poly(edge)))*[2400,2811]
    W[-1,0]=E[0,0]-1
    # Expand the mask slightly into the shared blank paper at each cut.
    W[:,1]-=2;E[:,1]-=2
    W[0,0]=28
    k=poly(W.tolist()+E.tolist()+[[1987,900],[2361,900],[2361,2786],[28,2786]],2811)
    for ring,pts,h in [(main,[(180,2654),(755,2654),(1464,2654),(770,2661),(818,2685)],2817),
       (inset,[(83,1701),(350,1610),(482,1578),(114,1600)],2817),
       (k,[(151,552),(588,283),(1291,284),(1574,285),(1860,285),(1899,2560)],2811)]:
        p=Polygon(np.array(ring)*[2400,h]);assert p.is_valid
        for xy in pts:assert p.covers(Point(xy)),xy
    return dict(main=main,inset=inset,s47=k)
if __name__=='__main__':dump(base/'47-masks.json',build())

"""Continuous Web Mercator footprint operations. Input masks use normalized scan UV."""
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import split
from shapely.geometry import LineString
from lab_coordinates import viewer_web
square=[[0,0],[1,0],[1,1],[0,1]]
class ImagePlane:
    def __init__(self,anchors,mask=square):
        self.a=anchors
        B=self.xy([[0,0],[1,0],[0,1]])
        self.origin=B[0]
        self.inverse=np.linalg.inv(B[1:]-B[0])
        self.face=Polygon(self.xy(mask))
        assert self.face.is_valid and self.face.area>0
    def xy(self,uv):return viewer_web(self.a,uv)
    def uv(self,xy):return (np.asarray(xy)-self.origin)@self.inverse
    def ring(self,p):
        if p.geom_type!='Polygon' or p.interiors:raise ValueError('Needs multiple masks or a hole')
        q=self.uv(p.exterior.coords[:-1])
        assert q.min()>-1e-7 and q.max()<1+1e-7
        q=q.clip(0,1)
        assert Polygon(self.xy(q)).symmetric_difference(p).area<.0001
        return q
def partition(first,second,line,first_seed):
    """Divide only shared coverage along a human-confirmed, crossing world polyline."""
    A,B=first.face,second.face
    common=A.intersection(B)
    if common.geom_type!='Polygon' or common.area<=0:raise ValueError('No single overlap')
    pieces=list(split(common,LineString(line)).geoms)
    if len(pieces)!=2:raise ValueError('Seam must split overlap once')
    from shapely.geometry import Point
    if pieces[1].contains(Point(first_seed)):pieces.reverse()
    if not pieces[0].contains(Point(first_seed)):raise ValueError('Unclear source side')
    X,Y=A.difference(pieces[1]),B.difference(pieces[0])
    assert X.intersection(Y).area<.0001
    assert A.union(B).symmetric_difference(X.union(Y)).area<.0001
    return first.ring(X),second.ring(Y)

"""Compute two render footprints for the connected drawing and its untracked inset."""
from joint import *
# Preserve the uppermost building, the western sheds and the inset's south extension.
def mask(points):return [[x/2400,y/2817] for x,y in points]
main=mask([(672,29),(2356,29),(2356,2783),(157,2783),(157,1890),(25,1890),(25,1782),(672,1782)])
inset=mask([(25,580),(435,580),(435,664),(567,664),(567,1759),(25,1759)])
def insetPoint(x,y):return joint(x-407,y+1226)
checks=[[458,773,1733001,0],[169,1021,1733036,1],[458,1128,1732993,0],[458,1342,1729386,0],[458,1571,1727970,0]]
if __name__=='__main__':
    checksEN=[(ft(insetPoint(x,y))-ft(target([x,y,i,v]))).round(1) for x,y,i,v in checks]
    print(checksEN)
    save('composition.json',dict(main=dict(a=cut(0,0,2400,2817),k=main),inset=dict(a=cut(-407,1226,1993,4043),k=inset),
     search=cut(25-407,580+1226,567-407,1759+1226),checks=checks,checkEN=checksEN))

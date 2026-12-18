from common import *
import plates
plates.D=here
# Use a private dictionary for each call. No file geometry is written.
render=plates.render
def compare(b,w,n,k=best,lines=True):
    plates.a=dict(a)
    if n==63 and k==best:plates.a[n]=local('trial.json')['63']
    return render(b,w,n,k,lines)
plates.render=compare
pair=[('63   /   Original',63,'original'),('63   /   Trial',63,best)]
plates.plate('forest','Forest Avenue    /    Two different street widths','Top, 14th east to 13th. Below, fixed 69 looking east from 13th and the modern reference in the same frame.',
    [((950,1590,1610,1910),pair),((1530,1590,2190,1910),[('69   /   Original retained',69,'original'),('Modern aerial','2023_2025_nc',best)])],780)
plates.plate('harrison','Harrison    /    Signs of local deterioration','Check the alley ends west of 14th in the first row and the surviving-house leads east of 14th in the second.',
    [((420,1320,1080,1670),pair),((970,1320,1630,1670),pair)],760)

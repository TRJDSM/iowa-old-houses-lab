from common import *
import tempfile
from PIL import ImageOps
def southern():
    result={}
    for n in (64,66):
        r=cache['scan']('02629_01_1901-%04d'%n)
        with Image.open(r['path']) as im:
            im.thumbnail((2400,3000),Image.Resampling.LANCZOS)
            result[n]=dict(source=r['scan'],sha256=r['sha256'],size=im.size)
            if n==64:im=im.transpose(Image.Transpose.ROTATE_270)
            im.save('/tmp/oih-work%d.png'%n)
            im.thumbnail((850,850));im.save('/tmp/oih-look%d.jpg'%n)
    record('south-sources.json',result)
if __name__=='__main__':southern()

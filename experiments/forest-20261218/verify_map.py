"""Exercise the same loopback harness with final trial set and geodetic checks."""
import runpy
from pathlib import Path
import sys
p=Path(__file__).parent
sys.argv=['map.py','--test']
# Attach additional assertions to the ephemeral test response only.
from unittest.mock import patch
old=Path.read_bytes
def read(f):
    data=old(f)
    if f.name!='check.js':return data
    return data.replace(b"fetch('result?OK",b"""
    el('sheet').value='63';el('sheet').onchange();el('orig').click()
    const first=sample();el('trial').click();assert(first!==sample())
    const img=base.getElement(), rect=img.getBoundingClientRect()
    assert(rect.width>0&&rect.height>0&&getComputedStyle(img).visibility==='visible')
    const temp=document.createElement('canvas'),g=temp.getContext('2d')
    g.drawImage(img,1518,415,10,10,0,0,10,10)
    assert(g.getImageData(0,0,10,10).data.some((v,i)=>i%4===0&&v>10))
    el('jump').selectedIndex=0;el('jump').onchange()
    const aimg=img.getBoundingClientRect(), view=el('map').getBoundingClientRect()
    assert(Math.abs(aimg.left+aimg.width*1518.657/2600-view.left-view.width/2)<2)
    assert(Math.abs(aimg.top+aimg.height*425.935/2142-view.top-view.height/2)<2)
    fetch('result?OK-63-and-aerial""")
with patch.object(Path,'read_bytes',read):runpy.run_path(str(p/'map.py'),run_name='__main__')

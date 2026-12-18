"""Run the preserved isolated test with only Sheet 73 input swapped in memory."""
from score import *
import sys, runpy
renderer_dir=D.parent/'renderer-20261218'
sys.path.insert(0,str(renderer_dir))
import inputs
original=inputs.inputs
def swap():
    assets,spec=original()
    assert spec['73']['anchors']==a[73]
    spec['73']['anchors']=anc[best]
    return assets,spec
inputs.inputs=swap
runpy.run_path(str(renderer_dir/'replay.py'),run_name='__main__')

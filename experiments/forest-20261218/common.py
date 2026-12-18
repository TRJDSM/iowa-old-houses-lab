import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'s73-20261218'))
from score import *
from challenge import place
from county import layer
from measure import uv
def local(name):return json.loads((here/name).read_text())
def record(name,data):save(here/name,data)
pins=local('legacy.json')['pins']

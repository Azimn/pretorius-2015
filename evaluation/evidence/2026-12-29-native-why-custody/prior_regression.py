import sys,json,sqlite3
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'2026-12-29-native-host-binding'))
import runner as r
original=r.setup
def setup(path,c):
 result=original(path,c)
 with sqlite3.connect(path) as cx:cx.execute('ALTER TABLE minimus_native_requests ADD COLUMN input_sha')
 return result
r.setup=setup
for c in json.loads((r.D/'fixture.json').read_text()):
 for binary,arm in zip(sys.argv[1:],('baseline','off','on')):
  r.run(binary,c,arm)

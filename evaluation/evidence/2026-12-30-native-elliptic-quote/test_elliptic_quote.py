import ctypes as C, json, pathlib, subprocess, tempfile, sys
rt=pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0,str(rt))
from test_dialogue_moves import Move,test
cases=[
('He said "The glass is clear." Why?', [2,1]),
('He said “The glass is clear.” How?', [2,1]),
('He said "The glass is clear." Who?', [2,1]),
('He said "The glass is clear." What?', [2,1]),
('He said "The glass is clear." When?', [2,1]),
('He said "The glass is clear." Where?', [2,1]),
('He said "The glass is clear." Which?', [2,1]),
('He said "The glass is clear." wHY?  ', [2,1]),
('He said “Who?” Why?', [2,1]),
('He said "I cannot say!" Why?', [2,1]),
('He said "I do not know."\tWhy?', [2,1]),
('He said "Why?"', [2]),
('He said "Why?" she asked.', [2]),
('He said "I do not know." Why.', [2]),
('He said "I do not know." Why now?', [2,1]),
('He said "I do not know." Why bother.', [2]),
('He said "I do not know." Why? she asked.', [3,0]),
('He said "Why?" "Why?"', [2]),
('He said "Why?"Why?', [3]),
('He said "Why?" I wonder why.', [2]),
('He said "Why?" I asked why?', [3]),
('He said "Why" Why?', [3]),
]
with tempfile.TemporaryDirectory() as td:
 for arm,macro in [('off',[]),('on',['-DMINIMUS_PRETORIUS_ELLIPTIC_QUOTE'])]:
  so=pathlib.Path(td)/(arm+'.so')
  subprocess.run(['gcc','-std=c99','-O2','-Wall','-Wextra','-Werror','-pedantic','-shared','-fPIC',*macro,str(rt/'dialogue_moves.c'),'-o',str(so)],check=True)
  lib=C.CDLL(str(so));print(json.dumps(dict(arm=arm,**test(lib))))
  f=lib.md_segment;f.argtypes=[C.c_char_p,C.c_size_t,C.POINTER(Move)];f.restype=C.c_int
  good=0
  for text,expected in cases:
   raw=text.encode();out=(Move*16)();n=f(raw,len(raw),out)
   got=[m.flags for m in out[:n]] if n>0 else None
   if n>0:
    assert b''.join(raw[m.offset:m.offset+m.length] for m in out[:n])==raw
   good+=got==expected
   print(json.dumps(dict(arm=arm,text=text,expected=expected,actual=got,passed=got==expected)))
  print(json.dumps(dict(arm=arm,passed=good,total=len(cases))))
  if arm=='on':assert good==len(cases)

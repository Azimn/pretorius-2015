"""Invoke actual native functions; preserve exact rendered response and id."""
import ctypes as C, json,sys,time
from pathlib import Path
p=Path(__file__).resolve().parent
class Result(C.Structure):
    _fields_=[('id',C.c_char_p),('speech',C.c_char_p)]
def load(path):
    lib=C.CDLL(str(Path(path).resolve()))
    lib.p99_render.argtypes=[C.c_char_p,C.c_size_t,C.c_int]
    lib.p99_render.restype=Result
    lib.p99_direct.argtypes=[C.c_char_p,C.c_size_t]
    lib.p99_direct.restype=Result
    return lib
acts={'opinion':0,'why':1,'challenge':2,'related':3}
def run(lib,r):
    b=r['input'].encode()
    result=lib.p99_direct(b,len(b)) if r['kind']=='direct' else lib.p99_render(b,len(b),acts.get(r['act'],-1))
    return dict(id=result.id.decode() if result.id else None,speech=result.speech.decode() if result.speech else None)
if __name__=='__main__':
    lib=load(sys.argv[1]);rows=json.loads((p/'native_cases.json').read_text())
    errs=0
    for r in rows:
        v=run(lib,r); ok=v['id']==r['id'] and v['speech']==r['expected']; errs+=not ok
        print(json.dumps(dict(test=r,result=v,ok=ok),ensure_ascii=False))
    print(f'{len(rows)-errs}/{len(rows)} exact',file=sys.stderr)
    sys.exit(bool(errs))

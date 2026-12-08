"""Fixed fresh visits. Record actual output, not an automatic relevance grade."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pach import Individual
from pach_unified import RecollectionVisit

def main():
    p=argparse.ArgumentParser();p.add_argument('probes',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    with a.output.open('x',encoding='utf-8') as out:
        for visit in json.loads(a.probes.read_text()):
            v=RecollectionVisit(Individual(),visit['id'])
            for i,raw in enumerate(visit['turns'],1):
                reply,trace=v.turn(raw)
                assert trace['calls']==0 and len(v.history)==i
                out.write(json.dumps(dict(id=visit['id'],turn=i,input=raw,reply=reply,trace=trace),ensure_ascii=False)+'\n')
if __name__=='__main__': main()

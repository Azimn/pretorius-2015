"""Execute all 500 entries, matched transfer, and unchanged adaptive controls."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from evaluation.pach_adaptive import Visitor
from evaluation.pach_ordinary_compare import run
from pach import Individual
from pach_film_opinions import FILM_OPINIONS,FilmOpinionVisit
from pach_opinions500 import BANK,OPINIONS500,OpinionBankVisit

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--probes",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--visitors",type=Path)
    p.add_argument("--sweep",action="store_true")
    a=p.parse_args()
    a.output.mkdir()
    prompts=json.loads(a.probes.read_text())
    goals=json.loads(a.visitors.read_text()) if a.visitors else None
    if a.sweep:
        with (a.output/"reachability.jsonl").open("x") as f:
            for card in BANK.values():
                v=OpinionBankVisit(Individual(),"sweep")
                for prefix in ("What do you make of","How do you feel about"):
                    q=f"{prefix} {card.topic}?"
                    r,t=v.turn(q)
                    assert r==card.speech and t["calls"]==0 and t["retrieved"]==[card.id+":exact"]
                    print(json.dumps(dict(topic=card.topic,group=card.group,id=card.id,input=q,
                                          reply=r,trace=t),ensure_ascii=False),file=f)
    for mode,cls in ((FILM_OPINIONS,FilmOpinionVisit),(OPINIONS500,OpinionBankVisit)):
        run(prompts.items(),cls,a.output/f"fixed-{mode}.jsonl")
        if goals:
            cards={x["key"]:x for x in goals["cards"]}
            for cohort in sorted(set(x["cohort"] for x in goals["visitors"])):
                people=[(x["key"],Visitor(x,cards)) for x in goals["visitors"] if x["cohort"]==cohort]
                assert len(people)==4
                run(people,cls,a.output/f"adaptive-{cohort}-{mode}.jsonl",True)

if __name__=="__main__":
    main()

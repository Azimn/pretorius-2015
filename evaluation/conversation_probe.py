"""Run conversational probes on the existing upstream interpreter. No runtime adaptation."""
import argparse,json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    sys.path.insert(0,str(a.engine.resolve()))
    from rivescript import RiveScript
    bot=RiveScript(utf8=False,strict=True)
    bot.load_file(str(ROOT/"authored/portable/pretorius.rive"))
    bot.sort_replies()
    random.seed(2015)
    data=json.loads((ROOT/"evaluation/conversation_probes.json").read_text(encoding="utf-8"))
    rows=[]
    for case in data["cases"]:
        for i,q in enumerate(case["turns"]):
            reply=bot.reply(case["id"],q)
            row={"case":case["id"],"turn":i,"input":q,"reply":reply}
            rows.append(row)
            print(json.dumps(row,ensure_ascii=False),flush=True)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(rows,indent=2),encoding="utf-8")
    assert all(x["reply"] and not x["reply"].startswith("ERR:") for x in rows)
if __name__=="__main__":main()

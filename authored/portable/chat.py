"""Interactive directly authored Pretorius reference. No LLM or learner."""
import argparse
import json
import random
import sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine",type=Path,help="Optional checkout of pinned RiveScript Python source")
    p.add_argument("--transcript",type=Path,help="Optional JSONL output (appended)")
    p.add_argument("--seed",type=int,default=2015)
    a=p.parse_args()
    if a.engine: sys.path.insert(0,str(a.engine.resolve()))
    try:
        from rivescript import RiveScript
    except ImportError:
        p.error("Install rivescript==1.15.0 or supply a complete source checkout and its six dependency.")
    random.seed(a.seed)
    bot=RiveScript(utf8=False,strict=True)
    bot.load_file(str(Path(__file__).with_name("pretorius.rive")))
    bot.sort_replies()
    print("Pretorius 2015, directly authored reference (June 1899). /quit exits.")
    print("Pretorius: Good evening. Do come in.")
    while True:
        try: text=input("Visitor: ").strip()
        except (EOFError,KeyboardInterrupt): break
        if text.casefold()=="/quit": break
        if not text: continue
        reply=bot.reply("visitor",text)
        print("Pretorius: "+reply)
        if a.transcript:
            with a.transcript.open("a",encoding="utf-8") as f:
                f.write(json.dumps({"input":text,"reply":reply},ensure_ascii=False)+"\n")
if __name__=="__main__":main()

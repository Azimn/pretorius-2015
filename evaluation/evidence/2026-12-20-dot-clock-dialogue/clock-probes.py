import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from pach import Individual
from pach_unified import RecollectionVisit
def visit(seq):
 v=RecollectionVisit(Individual(),"Guest")
 rows=[]
 for raw in seq:
  r,t=v.turn(raw);assert v.history[-1]==(raw,r)
  rows.append(dict(input=raw,reply=r,route=t['route'],retrieved=t.get('retrieved'),calls=t.get('calls'),active=v.public_thread.key if v.public_thread else None,bank=v.bank_topic,recorded=t.get('recorded')))
 return rows
opening=["Can we discuss repaired clocks?","Do go on."]
cases={
"observed":opening+["I am not persuaded.","Tell me more.","Actually, let us leave clocks alone.","Tell me more."],
"holds_1":opening+["Honestly, your argument has not quite persuaded me.","Could you say a little more?"],
"holds_2":opening+["I remain unconvinced.","Tell me more.","Well, let us leave clocks alone.","Why?"],
"release_actual":opening+["Actually, let us leave clocks alone.","Why?"],
"release_exact_topic":opening+["Actually, let us leave a repaired clock alone.","Why?"],
"quote":opening+['She said, "I am not persuaded."'],
"negation":opening+["I am not unpersuaded."],
"compound":opening+["I am not persuaded. Where is Paris?"],
"quote_release":opening+['He said, "Actually, let us leave clocks alone."'],
"unrelated_release":opening+["Actually, let us leave Henry alone."],
"compound_release":opening+["Actually, let us leave clocks alone. Where is Paris?"],
"unrelated_discussion":opening+["Do you have a favourite author?","I am not persuaded."],
"no_context":["I am not persuaded.","Actually, let us leave clocks alone."],
"stale_or_repeat":opening+["I am not persuaded.","I am not persuaded."],
"no_actual_bridge":["What do you think of a demonstration without records?","Actually, let us leave clocks alone."],
"modal_named_topic":opening+["Could you say a little more about mercury?"],
"other_topic":["What do you think of an elegant explanation?","I am not persuaded."],
}
print(json.dumps({k:visit(seq) for k,seq in cases.items()},ensure_ascii=False,indent=2))

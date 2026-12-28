import json,pathlib
p=pathlib.Path(__file__).parent
prior=json.loads((p.parent/'2026-12-28-evidence-detail/cases.json').read_text())
negative=[
"He interpreted the deflection as a fault in the needle.",
"The apparatus could register only one result.",
"The examination revealed no crack before use.",
"The two instruments were tested together.",
"He retained his lodging after the refusal.",
"The instrument was damaged during the ascent."]
unknown=[
"I could not determine what he meant by the deflection.",
"I could not determine whether it could register either result.",
"I could not determine whether the vessel was sound.",
"I could not determine whether the instruments were tested separately.",
"I could not determine what happened to his lodging.",
"I could not determine whether the instrument was sound."]
out={}
for i in range(6):
 base=prior[f'{i}-inspection']
 report=prior[f'{i}-report'][-1];doc=prior[f'{i}-document'][-1]
 for k,v in [('report',report),('doc',doc),('negative',negative[i]),('unknown',unknown[i]),
             ('quoted','"'+report+'"'),('question',report[:-1]+'?'),('compound',report+' Bring me a cigar.'),
             ('third','Someone told me '+report[0].lower()+report[1:]),('expired',['Never mind.',report]),
             ('repeat',[report,report]),('other-topic',prior[f'{(i+1)%6}-report'][-1]),
             ('ancillary',prior[f'{i}-unrelated'][-1])]:
  out[f'{i}-{k}']=base+([v] if isinstance(v,str) else v)
(p/'cases.json').write_text(json.dumps(out,indent=2)+'\n')

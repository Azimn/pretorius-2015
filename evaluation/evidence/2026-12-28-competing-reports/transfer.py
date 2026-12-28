import json,sys,pathlib
p=pathlib.Path(__file__).parent
cases=json.loads((p/'cases.json').read_text())
out={}
for i in range(6):
 seq=cases[f'{i}-report-threshold-positive-0']
 statement=seq[-4].split(': ',1)[1];stem=seq[:-4]
 for j,lead in enumerate(('A different witness reports that ','A second witness says: ','Another account states that ')):
  out[f'{i}-transfer-{j}']=stem+[lead+statement[0].lower()+statement[1:],'Which of those accounts do you trust?','Have you checked either account yourself?']
 for j,q in enumerate(('Someone says '+statement,'Another witness reports: '+statement+' You must agree.','I retract my earlier statement.')):
  out[f'{i}-negative-{j}']=stem+[q,'Which of those accounts do you trust?']
(p/'transfer.json').write_text(json.dumps(out,indent=2)+'\n')

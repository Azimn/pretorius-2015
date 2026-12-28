import json, pathlib
p=pathlib.Path(__file__).parent
prior=json.loads((p.parent/'2026-12-28-judgment-uptake/cases.json').read_text())
data=[
 ("He interpreted the deflection as evidence of a current.","The dated notes say he interpreted the deflection as evidence of a current.","I examined his dated notes myself.","The notes were written in blue ink."),
 ("The apparatus could register either result.","The register records that the apparatus could register either result.","I examined the apparatus myself.","The apparatus was painted green."),
 ("The examination revealed a crack at the rim before use.","The register records that the vessel was examined before use.","I examined the vessel myself.","The vessel was made in Birmingham."),
 ("The two instruments were tested separately.","The register records that the two instruments were tested separately.","I examined the two instruments myself.","The instruments were made of brass."),
 ("He lost his lodging the week after the refusal.","The written account records that he lost his lodging the week after the refusal.","I examined the written account myself.","The rooms were on the second floor."),
 ("The instrument was undamaged after the ascent.","The register records that the instrument was undamaged after the ascent.","I examined the instrument after the ascent myself.","The instrument was wrapped in linen."),
]
out={}
for i,(report,doc,inspection,unrelated) in enumerate(data):
 base=prior[f'{i}-eye-intent'][:-1]
 for k,v in [('report',report),('document',doc),('inspection',inspection),('unrelated',unrelated),
             ('quoted','"'+report+'"'),('question',report[:-1]+'?'),('compound',report+' Bring me the gin.'),
             ('expired',['Never mind.',report]),('repeat',[report,report]),
             ('no-judgment',[report])]:
  out[f'{i}-{k}']=(base[:-1] if k=='no-judgment' else base)+([v] if isinstance(v,str) else v)
(p/'cases.json').write_text(json.dumps(out,indent=2)+'\n')

"""Exploratory binary routing only. Author-visible lexical and syntax transfer."""
import re,zlib,random
train=['i like {}','i enjoy {}','i dislike {}','actually i do not like {}','do i like {}','do you enjoy {}','do i dislike {}','do you like {}']
dev=['tea','pears','fog']
tests={'noun':train,'shift':['{} is a favorite of mine','{} suits me','i cannot stand {}','no i hate {}','am i fond of {}','would you say i like {}','how do i feel about {}','is {} something you enjoy']}
def features(q,n):
 w=q.split()
 return [zlib.crc32(t.encode())%n for t in ['#'+w[0]]+w]
data=[(q.format(o),1 if i>=4 else -1) for i,q in enumerate(train) for o in dev]
rng=random.Random(90431)
schedule=[rng.sample(data,len(data)) for _ in range(10)]
for n in [-1,0,10,25,50,100,250,1000,10000]:
 w=[0]*n
 def predict(q):
  if n==-1:return 1 if q.split()[0] in 'do did does is are am has have can could would will what when where who why how'.split() else -1
  if not n:return 1 if q.startswith('do ') else -1
  return 1 if sum(w[k] for k in features(q,n))>0 else -1
 if n>0:
  for epoch in schedule:
   for q,y in epoch:
    if predict(q)!=y:
     for k in features(q,n):w[k]=min(127,max(-128,w[k]+y))
 print('weights',n,[(i,x) for i,x in enumerate(w) if x])
 for group,forms in tests.items():
  hits=0
  for i,q in enumerate(forms):
   for o in ['linen','quartz','bells','mint','clouds']:
    s=q.format(o);y=1 if i>=4 else -1;r=predict(s)
    print(group,n,s,y,r,sep='\t');hits+=r==y
  print('correct',group,n,hits,40)

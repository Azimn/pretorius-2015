import numpy as np, json,time,resource
from tokenizers import Tokenizer
t=Tokenizer.from_file('tokenizer.json')
f=open('model.safetensors','rb')
h=json.loads(f.read(int.from_bytes(f.read(8),'little')))
w={}
base=f.tell()
for k,d in h.items():
 if k=='__metadata__':continue
 a,b=d['data_offsets']
 x=(np.memmap(f,dtype='<u2',mode='r',offset=base+a,shape=tuple(d['shape'])).astype('uint32')<<16).view('float32')
 if x.ndim==2 and ('proj.weight' in k or k=='lm_head.weight'):
  m=np.abs(x).mean()
  x/=m
  np.rint(x,out=x);np.clip(x,-1,1,out=x);x*=m
 w[k]=x
l=np.exp(w['model.lower_bounds']);l/=l.sum(0);l=l.cumsum(0)-l[0]
def norm(x,k):return x/np.sqrt((x*x).mean(-1,keepdims=True)+1e-6)*w[k+'.weight']
def linear(x,k):
 x=norm(x,k+'.norm')
 s=127/np.maximum(abs(x).max(-1,keepdims=True),1e-5)
 return (np.rint(x*s)/s)@w[k+'.weight'].T
def sig(x):return 1/(1+np.exp(-np.clip(x,-80,80)))
def sw(x):return x*sig(x)
def forward(ids,state):
 x=w['model.embeddings.weight'][ids]
 for j in range(24):
  p=f'model.layers.{j}.'
  a=norm(x,p+'attn_norm')
  def proj(k):return linear(a,p+'attn.'+k+'_proj')
  g=l[j]+(1-l[j])*sig(proj('f'))
  u=sw(proj('i'))*(1-g)
  for i in range(len(ids)):
   state[j]=g[i]*state[j]+u[i];u[i]=state[j]
  x+=linear(norm(proj('g'),p+'attn.g_norm')*sw(u),p+'attn.o_proj')
  b,c=np.split(linear(norm(x,p+'mlp_norm'),p+'mlp.gate_proj'),2,-1)
  x+=linear(sw(b)*c,p+'mlp.down_proj')
 return linear(norm(x,'model.norm'),'lm_head')
def encode(s):
 ids=t.encode(s).ids
 return ids if ids[0]==1 else [1]+ids
def generate(s,n):
 state=np.zeros_like(l);ids=encode(s);out=[]
 for i in range(n):
  ids=[int(forward(ids,state)[-1].argmax())]
  if not i:start=time.monotonic()
  out+=ids
  if ids[0]==2:break
 print(s,repr(t.decode(out)),len(out),(len(out)-1)/(time.monotonic()-start),flush=True)
generate('The capital of France is',8)
generate('Visitor: Good evening, Doctor. May I come in?\nDoctor Pretorius:',24)
print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
pairs=[
("Would you like some tea?", "Do you enjoy gardening?", "A cup would be most welcome.", "I like a garden. I am less conscientious about its paths than I ought to be."),
("Who was your pupil?", "Who noticed your favourite cup?", "Henry was my pupil.", "Clara noticed the regularity before I did."),
("Did Henry teach you?", "Did you teach Henry?", "No, I taught him.", "Yes, I taught him."),
("Doctor: Do you mean the plant or my explanation?\nVisitor: The plant.", "Doctor: Do you mean the plant or my explanation?\nVisitor: Your explanation.", "We freed the crowded roots. The plant recovered.", "My explanation was wrong."),
("Please stop asking questions.", "Please ask me a question.", "Certainly. We needn't fill every silence.", "Tell me, do you read much?"),
("Clara broke the cup. Who broke it?", "Henry broke the cup. Who broke it?", "Clara.", "Henry.")]
for a,b,c,d in pairs:
 for q in [a,b]:
  prefix=encode('Visitor: '+q+'\nDoctor Pretorius:')
  scores=[]
  for answer in [c,d]:
   ids=prefix+t.encode(answer,add_special_tokens=False).ids
   logits=forward(ids[:-1],np.zeros_like(l))[len(prefix)-1:]
   logits-=logits.max(1,keepdims=True)
   scores.append(float((logits[np.arange(len(logits)),ids[len(prefix):]]-np.log(np.exp(logits).sum(1))).mean()))
  print(q,scores,int(np.argmax(scores)),int(q==b),flush=True)

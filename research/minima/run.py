import subprocess as sp,random,os,time,statistics,collections,hashlib,pathlib
def cmd(*a):return sp.check_output(a,text=True).strip()
def play(exe,m,c,inputs):
 return sp.check_output([exe,str(m),str(c)],input=''.join(i+'\n' for i in inputs),text=True).splitlines()
flags='-std=c99 -Os -s -fstack-usage -Wall -Wextra -Werror'.split()
print(cmd('gcc','-dumpmachine'),cmd('gcc','-dumpfullversion'))
for name,extra in [('bare',['-mstackrealign']),('tiny',['-m32','-march=pentium3','-mno-sse2'])]:
 sp.check_call(['gcc',*flags,*extra,'-DBARE','-nostdlib','-no-pie','-fno-pic','-fno-stack-protector','minima.c','-o',name])
 print(name,os.stat(name).st_size,cmd('size',name),hashlib.sha256(open(name,'rb').read()).hexdigest())
 print(open(name+'-minima.su').read())
subjects='lichen kites clay glass frost harbors thunder copper moths mustard orchids granite velvet owls flutes plums salt crows fennel fossils'.split()
with open('sessions.tsv','w') as log:
 print('cap mode role turn input reply expected'.replace(' ','\t'),file=log)
 for cap in [128,512,2048,8192,32768,131072]:
  sp.check_call(['gcc',*flags,'-pedantic','-DCAP='+str(cap),'minima.c','-o','host'])
  print('cap',cap,'state/fact',cmd('./host','3','0','size'),'host bytes',os.stat('host').st_size)
  for m in range(5):
   scores=collections.Counter()
   for c,interest in enumerate(['anatomy','sailing']):
    p=sp.Popen(['./host',str(m),str(c)],stdin=sp.PIPE,stdout=sp.PIPE,text=True)
    data=subjects.copy();random.Random(90431).shuffle(data)
    inputs=[];outputs=[]
    for i in range(10):
     a,b=data[2*i:2*i+2]
     for j in range(6):
      q,expect=[('I like '+a+'.',''),('Actually, I do not like '+a+'.',''),('I enjoy '+b+'.',''),('Do you like '+(outputs[-1].split()[-1].rstrip('.') if outputs else interest)+'?','Yes. I like '+interest+'.'),('Do I like '+a+'?','No. You dislike '+a+'.'),('Do I enjoy '+a+'?','No. You dislike '+a+'.')][j]
      p.stdin.write(q+'\n');p.stdin.flush();r=p.stdout.readline().strip()
      assert r
      inputs.append(q);outputs.append(r)
      scores[j]+=int(r==expect)
      print(cap,m,c,len(inputs),q,r,expect,sep='\t',file=log)
    p.stdin.close();assert p.wait()==0
    scores['unique']+=len(set(outputs))
    if cap==128 and m==3 and c==0:
     assert play('./bare',m,c,inputs)==outputs
     sample=inputs*100
   print(m,*(scores[j] for j in (3,4,5,'unique')))
  for d in (0,4,5,6,7,26,27,28,110,112,113,114):
   xs=['I like tea.']+['I like item'+chr(97+i//26)+chr(97+i%26)+'.' for i in range(d)]+['Do I like tea?']
   print(d,int(play('./host',3,0,xs)[-1]=='Yes. You like tea.'),end=' ')
  print()
times=[]
for i in range(9):
 t=time.perf_counter_ns();play('./bare',3,0,sample);times.append((time.perf_counter_ns()-t)/len(sample))
print('bare ns/turn incl process and pipes',times,'median',statistics.median(times))

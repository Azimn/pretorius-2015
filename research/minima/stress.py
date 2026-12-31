"""Exploratory, after M0. Same code with smaller stores."""
import subprocess as s
for slots in range(1,9):
 s.check_call(['gcc','-std=c99','-pedantic','-Os','-DCAP='+str(2+18*slots),'minima.c','-o','small'])
 passed=[]
 for n in range(9):
  items=['I like '+x+'.' for x in 'fog tea clay plums kites owls salt ice'.split()[:n]]
  qs=['I like pears.','Actually, I dislike pears.']+items+['Do I like pears?','Do you like anatomy?','Do I like thunder?']
  r=s.check_output(['./small'],input='\n'.join(qs)+'\n',text=True).splitlines()
  if r[-3:]==['No. You dislike pears.','Yes. I like anatomy.','I cannot say.']:passed.append(n)
  print(slots,n,*r[-3:],sep='\t')
 print('slots',slots,'bytes',2+18*slots,'pass',passed)

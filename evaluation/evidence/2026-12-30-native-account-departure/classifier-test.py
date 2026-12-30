import pathlib, subprocess, tempfile
p=pathlib.Path("native/research/minimus/runtime/certified_situated.h")
s=p.read_text()
def fn(name):
 start=s.index("static int "+name+"(") if name=="co_is_departure" else s.index("static const char *"+name+"(")
 return s[start:s.index("\n}",start)+2]
src='#include <string.h>\n#include <assert.h>\n#include <stdio.h>\n'+fn("co_is_departure")+'\n'+'''
int main(void){
 const char *yes[]={"I hear Henry Frankenstein say: I must be going.","I hear Henry Frankenstein say: I must leave.","I hear Henry Frankenstein say: Goodbye.","I hear Henry Frankenstein say: I shall take my leave."};
 const char *no[]={"I hear Henry Frankenstein say: I must not leave.","I hear Henry Frankenstein say: He said \\"I must leave.\\"","I hear Henry Frankenstein say: I must leave. Why?","I hear Henry Frankenstein say: I must be going to the laboratory.","I hear Henry Frankenstein say: Must I leave?","I hear Henry Frankenstein say: They are going.","Goodbye."};
 for(size_t i=0;i<sizeof yes/sizeof *yes;i++)assert(co_is_departure(yes[i]));
 for(size_t i=0;i<sizeof no/sizeof *no;i++)assert(!co_is_departure(no[i]));
 puts("11/11 actual extracted native classifier controls passed");
}
'''
with tempfile.TemporaryDirectory() as td:
 f=pathlib.Path(td)/'check.c';f.write_text(src)
 subprocess.run(['cc','-std=c99','-Wall','-Werror',str(f),'-o',td+'/check'],check=True)
 subprocess.run([td+'/check'],check=True)

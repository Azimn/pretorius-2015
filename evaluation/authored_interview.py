"""Execute isolated authored ChatScript control and record exploratory dialogues."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from native_bridge import volley
from native_benchmark import wait_server
from pretorius import Doctor

CASES=[
    ["Hello.","How do you earn your living?","What subjects interest you?","Why?","I see.","I brought a book.","What do you like to read?","Good night."],
    ["May I bring you some tea?","I bought a pie.","Let's eat before we talk about experiments.","Do you have any friends?","Who is Clara?","I think Clara understands you.","Never mind."],
    ["Tell me about your laboratory ledger.","Go on.","Did you admit Lenz was right?","Why?","Go on.","What did Kappel do?","Let's talk about something else."],
    ["An experiment of mine has failed.","It was the instrument.","The telescope is damaged.","No.","I think you are mistaken.","Why?","Thank you."],
    ["Do you like the theatre?","Who is Theodor?","What is your opinion of a clock that is alive?","Why do you think that?","What are your weaknesses?","Would you like some gin?"],
    ["I had a bad day.","I lost something important.","I am sorry.","I don't understand.","I have no particular question.","What would you like to discuss?","Yo dog.","Goodbye."]
]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chatscript",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    cs=a.chatscript.resolve()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    for name in ("LOGS","USERS","TMP","TOPIC","VERIFY"): (cs/name).mkdir(exist_ok=True)
    shutil.copytree(ROOT/"authored"/"RAWDATA",cs/"RAWDATA",dirs_exist_ok=True)
    # The pinned executable has successfully built the stock filesHarry.txt.
    # Reuse that known entry-point name in this disposable checkout, not the
    # live learner or upstream repo. Keep an explicit root-level copy as well.
    filelist="RAWDATA/PRETORIUSREF/control.top\nRAWDATA/PRETORIUSREF/topics.top\n"
    (cs/"RAWDATA"/"filesHarry.txt").write_text(filelist,encoding="utf-8")
    (cs/"filesHarry.txt").write_text(filelist,encoding="utf-8")
    for rel in filelist.splitlines(): assert (cs/rel).is_file(),rel
    print("Build root:",cs,"file list:",(cs/"filesHarry.txt").read_text(),flush=True)
    exe=cs/"BINARIES"/"LinuxChatScript64";exe.chmod(exe.stat().st_mode|0o111)
    with (out/"build.log").open("w") as log:
        result=subprocess.run([str(exe),"local","build1=filesHarry.txt"],cwd=cs,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,timeout=180)
    print((out/"build.log").read_text(errors="replace"),flush=True)
    if result.returncode:
        # Preserve compiler diagnostics, normally written in LOGS rather than stdout.
        for f in list((cs/"LOGS").glob("*.txt"))+list((cs/"USERS").glob("*build*log*.txt")):
            shutil.copy2(f,out/("compiler-"+f.name))
            print(f.name,f.read_text(errors="replace")[-16000:],flush=True)
        raise RuntimeError("Authored ChatScript build returned "+str(result.returncode))
    with (out/"server.log").open("w") as log:
        proc=subprocess.Popen([str(exe),"port=1025"],cwd=cs,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
        try:
            wait_server(proc,1025,"pretoriusref")
            rows=[]
            for i,case in enumerate(CASES):
                user="refcase"+str(i)
                greeting=volley(1025,user,"pretoriusref","")
                d=Doctor(":memory:",seed=2015,learn=False)
                try:
                    for q in case:
                        row={"case":i,"input":q,"authored":volley(1025,user,"pretoriusref",q),"python_reference":d.respond(q,speaker="Visitor",origin="evaluation")}
                        rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
                finally: d.close()
            (out/"interviews.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
            assert any("septimus" in x["authored"].lower() or "scientist" in x["authored"].lower() or "research" in x["authored"].lower() for x in rows), "No evidence custom authoring was loaded"
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=="__main__":main()

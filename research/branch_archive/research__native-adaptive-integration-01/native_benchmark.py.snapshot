"""Run the real upstream Harry and native Pretorius on identical conversations.

Uses a pinned ChatScript checkout, its shipped Linux executable, and isolated
temporary server processes. This is a transcript-based smoke/quality pilot,
not a blind human evaluation or a test of autonomous linguistic development.
"""
import argparse
import json
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path
from native_bridge import volley, NativeDialogue, NO_MATCH
from pretorius import Doctor

ROOT=Path(__file__).resolve().parent
CASES=[
    ["My experiment failed.","Yes.","No."],
    ["The apparatus is broken.","No.","What do you suggest?"],
    ["I have come to see you, but I have no particular question.","I like books."],
    ["I disagree with the evidence.","What do you think?"],
    ["I lost my notebook.","No.","I am not certain."],
    ["I am retired from experimental science.","What about an artificial living organism?"],
    ["The telescope is damaged.","Yes.","Thank you."],
    ["I have a question about music.","Goodbye."],
]
def run_cmd(cmd,cwd,log):
    with log.open("w",encoding="utf-8") as out:
        result=subprocess.run(cmd,cwd=cwd,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,timeout=180)
    print(log.read_text(encoding="utf-8",errors="replace")[-10000:],flush=True)
    if result.returncode: raise RuntimeError("ChatScript build failed: "+str(result.returncode))
def wait_server(proc,port,bot,probe_user=None):
    for i in range(80):
        if proc.poll() is not None: raise RuntimeError("ChatScript server exited: "+str(proc.returncode))
        try:
            reply=volley(port,probe_user or "healthprobe"+bot,bot,"",timeout=2)
            if reply: return
        except (OSError,ValueError): pass
        time.sleep(.25)
    raise RuntimeError("ChatScript server not ready")
def native_turns(port,bot):
    result=[]
    for i,case in enumerate(CASES):
        user="p2015case"+str(i)+bot
        greeting=volley(port,user,bot,"")
        turns=[]
        for prompt in case:
            reply=volley(port,user,bot,prompt)
            turns.append({"input":prompt,"reply":reply})
        result.append({"case":i,"greeting":greeting,"turns":turns})
    return result
def python_turns(port=None):
    result=[]
    for i,case in enumerate(CASES):
        d=Doctor(":memory:",seed=2015,native=NativeDialogue(port) if port else None)
        try:
            turns=[]
            for prompt in case:
                reply=d.respond(prompt,speaker="Visitor")
                row=d.db.execute("SELECT rule_id FROM turns ORDER BY id DESC LIMIT 1").fetchone()
                turns.append({"input":prompt,"reply":reply,"rule":row[0]})
            result.append({"case":i,"turns":turns})
        finally: d.close()
    return result
def serve(exe,cs,port,bot,output):
    log=output/(bot+"-server.log")
    with log.open("w",encoding="utf-8") as out:
        proc=subprocess.Popen([str(exe),"port="+str(port)],cwd=cs,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
        try:
            wait_server(proc,port,bot)
            result=native_turns(port,bot)
            if bot=="pretorius":
                hybrid=python_turns(port)
                # Native server must actually honor topic and rejoinder, not
                # silently fall through to the Python reference or stock Harry.
                assert "apparatus" in result[0]["turns"][0]["reply"].lower(),result[0]
                assert "instrument" in result[0]["turns"][1]["reply"].lower(),result[0]
                assert "replacement" in result[1]["turns"][0]["reply"].lower(),result[1]
                assert "without it" in result[1]["turns"][1]["reply"].lower(),result[1]
                assert any(t.get("rule","").startswith("native:") for c in hybrid for t in c["turns"]),hybrid
                # No external learning or style imitation on the native layer;
                # knowledge retention is still handled by the Python learner.
                d=Doctor(":memory:",seed=2015,native=NativeDialogue(port))
                try:
                    d.respond("Zelpharium is a fictional mineral.")
                    assert "fictional mineral" in d.respond("What is zelpharium?")
                    d.respond("My experiment failed.")
                    d.respond("Yes.")
                    assert d.db.execute("SELECT rule_id FROM turns ORDER BY id DESC LIMIT 1").fetchone()[0].startswith("native:")
                finally: d.close()
                return result,hybrid
            return result,None
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill();proc.wait()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chatscript",required=True,type=Path)
    p.add_argument("--output",type=Path,default=Path("native-results"))
    p.add_argument("--port",type=int,default=1025)
    a=p.parse_args()
    cs=a.chatscript.resolve()
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=True)
    # Git does not preserve empty writable runtime directories.
    for name in ("LOGS","USERS","TMP","TOPIC","VERIFY"):
        (cs/name).mkdir(exist_ok=True)
    exe=cs/"BINARIES"/"LinuxChatScript64"
    exe.chmod(exe.stat().st_mode|0o111)
    run_cmd([str(exe),"local","build1=filesHarry.txt"],cs,output/"harry-build.log")
    harry,_=serve(exe,cs,a.port,"harry",output)
    shutil.copytree(ROOT/"native"/"PRETORIUS",cs/"RAWDATA"/"PRETORIUS",dirs_exist_ok=True)
    # Use the explicit build-list lookup proven by authored_interview.py.
    # Preserve the old compiler exit status and benchmark assertions.
    filelist="RAWDATA/PRETORIUS/control.top\nRAWDATA/PRETORIUS/conversation.top\n"
    for base in (cs,cs/"RAWDATA"):
        (base/"filesPretorius.txt").write_text(filelist,encoding="utf-8")
    buildmap=cs/"TOPIC"/"BUILD1"/"map1.txt"
    if buildmap.exists(): buildmap.unlink()
    try:
        run_cmd([str(exe),"root="+str(cs),"local","userlogging=file",
                 "buildfiles="+str(cs/"RAWDATA"),"build1=filesPretorius.txt"],
                cs,output/"pretorius-build.log")
    finally:
        for f in list((cs/"LOGS").glob("*.txt"))+list((cs/"USERS").glob("*build*log*.txt")):
            shutil.copy2(f,output/("compiler-"+f.name))
            if "build" in f.name or "exit" in f.name:
                print(f.name,f.read_text(errors="replace")[-24000:],flush=True)
        if buildmap.exists(): shutil.copy2(buildmap,output/"compiled-map.txt")
    native,hybrid=serve(exe,cs,a.port+1,"pretorius",output)
    result={"upstream_harry":harry,"python_reference":python_turns(),"native_pretorius":native,"hybrid_pretorius":hybrid}
    (output/"comparison.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2),flush=True)
if __name__=="__main__": main()

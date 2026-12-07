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
    p.add_argument("--expanded",action="store_true")
    p.add_argument("--semantic",action="store_true")
    p.add_argument("--probe-file",type=Path)
    p.add_argument("--diagnostics",action="store_true")
    p.add_argument("--pattern-diagnostics", action="store_true",
                   help="Run fixed practical pattern diagnostics in an isolated test server")
    p.add_argument("--native-route-trace", action="store_true",
                   help="Record native rule IDs for a synthetic batch without changing replies")
    p.add_argument("--dialogue-repair",action="store_true")
    p.add_argument("--donor-batch",action="store_true")
    p.add_argument("--scene-batch",action="store_true")
    p.add_argument("--general-layer",action="store_true",
                   help="Opt in to the imported native general speech-act families")
    p.add_argument("--practical-dialogue", action="store_true",
                   help="Opt in to bounded native references and practical dialogue")
    p.add_argument("--interactive",action="store_true")
    p.add_argument("--proposition-visit", action="store_true",
                   help="Opt-in proposition and initiative layer; preserves other controls")
    p.add_argument("--visitor-role", choices=("visitor", "collaborator"), default="visitor")
    p.add_argument("--idle-seconds", type=float, default=22)
    p.add_argument("--port", type=int, default=1025)
    p.add_argument("--engine",type=Path,help="Explicit engine executable, e.g. source-built ChatScript")
    a=p.parse_args()
    if a.practical_dialogue:
        a.general_layer = True
    if a.general_layer:
        a.scene_batch = True
    if a.native_route_trace and (a.interactive or a.diagnostics):
        p.error("--native-route-trace is for isolated batch evaluation only")
    if a.proposition_visit and not (a.scene_batch and a.interactive):
        p.error("--proposition-visit requires --scene-batch --interactive")
    if a.idle_seconds < 0:
        p.error("--idle-seconds may be zero to disable initiative or positive")
    if a.scene_batch: a.donor_batch=True
    if a.donor_batch: a.dialogue_repair=True
    cs=a.chatscript.resolve()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    for name in ("LOGS","USERS","TMP","TOPIC","VERIFY"): (cs/name).mkdir(exist_ok=True)
    shutil.copytree(ROOT/"authored"/("dialogue/RAWDATA" if a.dialogue_repair else "semantic/RAWDATA" if a.semantic else "expanded/RAWDATA" if a.expanded else "RAWDATA"),cs/"RAWDATA",dirs_exist_ok=True)
    # Exercise the source-built engine rather than assuming that the bundled
    # Linux executable exactly corresponds to the pinned source.
    filelist="RAWDATA/PRETORIUSREF/control.top\nRAWDATA/PRETORIUSREF/topics.top\n"
    if a.semantic or a.dialogue_repair: filelist="RAWDATA/PRETORIUSREF/semantic.top\n"+filelist
    if a.dialogue_repair: filelist="RAWDATA/PRETORIUSREF/preferences.top\n"+filelist
    if a.donor_batch:
        donor=ROOT/"authored"/"dialogue"/"donors"
        shutil.copy2(donor/"batch01.top",cs/"RAWDATA"/"PRETORIUSREF"/"batch01.top")
        shutil.copy2(donor/"control.top",cs/"RAWDATA"/"PRETORIUSREF"/"control.top")
        filelist="RAWDATA/PRETORIUSREF/batch01.top\n"+filelist
    if a.scene_batch:
        scene=ROOT/"authored"/"dialogue"/"scenes"
        shutil.copy2(scene/"scenes.top",cs/"RAWDATA"/"PRETORIUSREF"/"scenes.top")
        shutil.copy2(scene/"control.top",cs/"RAWDATA"/"PRETORIUSREF"/"control.top")
        filelist="RAWDATA/PRETORIUSREF/scenes.top\n"+filelist
    if a.general_layer:
        general=ROOT/"authored"/"dialogue"/"general"
        raw=cs/"RAWDATA"/"PRETORIUSREF"
        shutil.copy2(general/"integrated_control.top",raw/"control.top")
        for name in ("general.top","social.top"):
            shutil.copy2(general/name,raw/name)
        filelist="RAWDATA/PRETORIUSREF/general.top\nRAWDATA/PRETORIUSREF/social.top\n"+filelist
    if a.practical_dialogue:
        practical = ROOT/"authored"/"dialogue"/"practical"
        shutil.copy2(practical/"integrated_control.top", raw/"control.top")
        shutil.copy2(practical/"social.top", raw/"social.top")
        shutil.copy2(practical/"conversation.top", raw/"conversation.top")
        filelist = "RAWDATA/PRETORIUSREF/conversation.top\n" + filelist
    route_log = cs/"TMP"/"p15-route.txt"
    if a.native_route_trace:
        route_log.unlink(missing_ok=True)
        control_file = cs/"RAWDATA"/"PRETORIUSREF"/"control.top"
        ctl = control_file.read_text(encoding="utf-8")
        marker = "$cs_control_main = ~ref_control"
        if marker not in ctl:
            raise RuntimeError("Route instrumentation requires the expected authored controller")
        if a.general_layer:
            marker = "$cs_control_post = ~ref_general_post"
            if marker not in ctl:
                raise RuntimeError("General-layer trace requires the normal post-pass")
            ctl = ctl.replace(marker, "$cs_control_post = ~ref_route_trace", 1)
            ctl += ('\ntopic: ~ref_route_trace system ()\nt: () '
                    'if (%response == 0) { ^log(FILE TMP/p15-route.txt %user %input POST_FALLBACK "\\n") } '
                    'else { ^log(FILE TMP/p15-route.txt %user %input ^responseruleid(-1) "\\n") } '
                    'nofail(TOPIC ^gambit(~ref_general_post))\n')
        else:
            ctl = ctl.replace(marker, marker+"\n$cs_control_post = ~ref_route_trace", 1)
            ctl += '\ntopic: ~ref_route_trace system ()\nt: ^log(FILE TMP/p15-route.txt %user %input ^responseruleid(-1) "\\n")\n'
        control_file.write_text(ctl, encoding="utf-8")
    for base in (cs,cs/"RAWDATA"):
        (base/"filesPretoriusRef.txt").write_text(filelist,encoding="utf-8")
    exe=a.engine.resolve() if a.engine else cs/"BINARIES"/"LinuxChatScript64"
    exe.chmod(exe.stat().st_mode|0o111)
    buildmap=cs/"TOPIC"/"BUILD1"/"map1.txt"
    if buildmap.exists(): buildmap.unlink()
    command=[str(exe),"root="+str(cs),"local","userlogging=file",
        "buildfiles="+str(cs/"RAWDATA"),"build1=filesPretoriusRef.txt"]
    if shutil.which("strace"):
        command=["strace","-f","-e","trace=openat","-o",str(out/"file-access.log")]+command
    result=None
    try:
        with (out/"build.log").open("w") as log:
            result=subprocess.run(command,cwd=cs,stdin=subprocess.DEVNULL,
                stdout=log,stderr=subprocess.STDOUT,timeout=90)
    finally:
        print((out/"build.log").read_text(errors="replace")[-24000:],flush=True)
        for f in list((cs/"LOGS").glob("*.txt"))+list((cs/"USERS").glob("*build*log*.txt")):
            shutil.copy2(f,out/("compiler-"+f.name))
            if "build" in f.name or "exit" in f.name:
                print(f.name,f.read_text(errors="replace")[-24000:],flush=True)
        if (out/"file-access.log").exists():
            print("\n".join(x for x in (out/"file-access.log").read_text(errors="replace").splitlines()
                if "filesPretoriusRef" in x or "PRETORIUSREF/" in x)[-12000:],flush=True)
    if result.returncode:
        raise RuntimeError("Source-engine compiler returned "+str(result.returncode))
    if not buildmap.exists() or "~ref_occupation" not in buildmap.read_text(errors="replace").lower():
        raise RuntimeError("Compiler did not generate the reference topic map")
    if a.general_layer and "~ref_general_fallback" not in buildmap.read_text(errors="replace").lower():
        raise RuntimeError("Compiler did not generate the general-layer topic map")
    shutil.copy2(buildmap,out/"compiled-map.txt")
    server_args=[str(exe),"port="+str(a.port),"interface=127.0.0.1","nodebug"]
    if a.diagnostics or a.pattern_diagnostics:
        # Disposable CI checkout only. No user-provided command strings.
        (cs/"authorizedIP.txt").write_text("127.0.0.1\n",encoding="ascii")
        server_args=[str(exe),"port="+str(a.port),"interface=127.0.0.1","authorize=127.0.0.1"]
    with (out/"server.log").open("w") as log:
        proc=subprocess.Popen(server_args,cwd=cs,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
        try:
            wait_server(proc,a.port,"pretoriusref")
            if a.diagnostics:
                from evaluation.native_diagnostics import diagnose
                diagnose(a.port,out)
            if a.pattern_diagnostics:
                from evaluation import native_diagnostics
                native_diagnostics.COMMANDS = [
                    ":prepare I will bring it back tomorrow, I promise.",
                    ":prepare Never mind.",
                    ":prepare Do you play?",
                    ":prepare Must art be useful?",
                    ":testtopic ~ref_practical_requests I will bring it back tomorrow, I promise.",
                    ":testtopic ~ref_practical_context Never mind.",
                    ":testtopic ~ref_practical_ideas Must art be useful?",
                ]
                native_diagnostics.diagnose(a.port, out)
            if a.proposition_visit:
                from uuid import uuid4
                from proposition_visit import interactive_foreground
                user = "prop" + uuid4().hex
                def foreground_native(q, reset):
                    nonlocal user
                    if reset:
                        # Do not inherit a ChatScript rejoinder whose actual
                        # preceding reply was delivered by the foreground.
                        user = "prop" + uuid4().hex
                        volley(a.port, user, "pretoriusref", "")
                    return volley(a.port, user, "pretoriusref", q)
                interactive_foreground(foreground_native, out, a.visitor_role, a.idle_seconds)
                return
            if a.interactive:
                user="interactive_visitor"
                print("Pretorius: "+volley(a.port,user,"pretoriusref",""),flush=True)
                with (out/"interactive.jsonl").open("a",encoding="utf-8") as transcript:
                    while True:
                        try: q=input("Visitor: ").strip()
                        except (EOFError,KeyboardInterrupt): break
                        if q.casefold()=="/quit": break
                        if not q: continue
                        reply=volley(a.port,user,"pretoriusref",q)
                        print("Pretorius: "+reply,flush=True)
                        transcript.write(json.dumps({"input":q,"reply":reply},ensure_ascii=False)+"\n");transcript.flush()
                return
            rows=[]
            cases=CASES
            if a.probe_file:
                cases=cases+[x["turns"] for x in json.loads(a.probe_file.read_text(encoding="utf-8"))["cases"]]
            for i,case in enumerate(cases):
                user="refcase"+str(i)
                greeting=volley(a.port,user,"pretoriusref","")
                d=Doctor(":memory:",seed=2015,learn=False)
                try:
                    for q in case:
                        row={"case":i,"input":q,"authored":volley(a.port,user,"pretoriusref",q),"python_reference":d.respond(q,speaker="Visitor",origin="evaluation")}
                        rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
                finally: d.close()
            (out/"interviews.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
            if a.native_route_trace:
                if not route_log.exists():
                    raise RuntimeError("No native route evidence recorded")
                shutil.copy2(route_log,out/"native-routes.txt")
            assert any("septimus" in x["authored"].lower() or "scientist" in x["authored"].lower() or "research" in x["authored"].lower() for x in rows), "No evidence custom authoring was loaded"
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            if a.diagnostics:
                for f in (cs/"USERS").rglob("*diagnostic*"):
                    if f.is_file():
                        shutil.copy2(f,out/("diagnostic-"+f.name))
                        if f.suffix==".txt": print("DIAGNOSTIC USER LOG",f.name,f.read_text(errors="replace")[-24000:],flush=True)
                for f in (cs/"LOGS").glob("*.txt"):
                    shutil.copy2(f,out/("runtime-"+f.name))
if __name__=="__main__":main()

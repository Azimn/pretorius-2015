"""Compatible, offline subset only; never executes donor system, network or learning tags."""
import csv
import json
from pathlib import Path
import random
import re
import sys
import signal
import types
from collections import Counter
from xml.etree import ElementTree as ET

def reject_js(*args, **kwargs):
    raise RuntimeError("Scripting disabled")

js = types.ModuleType("js2py")
js.eval_js = reject_js
sys.modules["js2py"] = js
from pyaiml21 import Bot
from pyaiml21.parser import AIMLParser, Logger

BLOCKED = {"sraix","system","javascript","learn","learnf","search","oob","eval",
           "gossip","schedule","od","url"}

class Substitutions:
    def __init__(self, rows):
        self.mapping = {k.casefold():v for k,v in rows if k}
        self.regex = re.compile("|".join(map(re.escape, sorted(self.mapping,key=len,reverse=True))),re.I) if self.mapping else None
    def sub(self, text):
        return self.regex.sub(lambda m:self.mapping[m[0].casefold()], " "+text+" ").strip() if self.regex else text

def read_text(p):
    try:
        return p.read_text(encoding='utf-8-sig')
    except UnicodeDecodeError:
        return p.read_text(encoding='cp1252')

def load(path):
    bot = Bot()
    bot.config.default_answer = "<NO MATCH>"
    lib = path/"lib" if (path/"lib").exists() else path
    config = lib/"config"
    for p in sorted(lib.rglob("*.properties")):
        bot.add_properties(dict(json.loads(read_text(p))))
    for p in sorted(lib.rglob("*.pdefaults")):
        bot.config.predicate_defaults.update(dict(json.loads(read_text(p))))
    for stem,target in (("properties", bot.config.properties),("predicates",bot.config.predicate_defaults)):
        if (p:=config/(stem+".txt")).exists():
            target.update(dict(line.strip().split(":",1) for line in read_text(p).splitlines() if ":" in line))
    for name in ["normal","denormal","gender","person","person2"]:
        if (p:=config/(name+".txt")).exists():
            rows = [r for r in csv.reader(read_text(p).splitlines()) if len(r)==2]
        elif (p:=lib/"substitutions"/(name+".substitution")).exists():
            rows = json.loads(read_text(p))
        else:
            continue
        setattr(bot.config,{"normal":"normalize","denormal":"denormalize"}.get(name,name),Substitutions(rows))
    for p in sorted((lib/"sets").glob("*")):
        if p.suffix==".set":
            rows = [" ".join(r) for r in json.loads(read_text(p))]
        elif p.suffix==".txt":
            rows = read_text(p).splitlines()
        else:
            continue
        rows = {v.strip().upper() for v in rows if v.strip()}
        if rows: bot.load_set(p.stem,rows)
    for p in sorted((lib/"maps").glob("*")):
        if p.suffix==".map":
            rows=json.loads(read_text(p))
        elif p.suffix==".txt":
            rows=[r.split(":",1) for r in read_text(p).splitlines() if ":" in r]
        else:
            continue
        bot.load_map(p.stem,{k.strip().upper():v for k,v in rows if k.strip()})
    counts=Counter()
    parser=AIMLParser()
    parser.known_tags=bot._parse_tags
    files=sorted((lib/"aiml" if (lib/"aiml").is_dir() else lib).glob("*.aiml"))
    for p in files:
        try:
            root=ET.parse(p).getroot()
        except ET.ParseError:
            counts["malformed_xml_files"]+=1
            continue
        groups=[(root,None)]+[(t,t.attrib["name"]) for t in root.findall("topic")]
        counts["not_top_or_direct_topic"]+=sum(1 for _ in root.iter("category"))-sum(len(g.findall("category")) for g,_ in groups)
        for group, topic in groups:
            for cat in group.findall("category"):
                counts["source"]+=1
                if any(n.tag.lower() in BLOCKED for n in cat.iter()):
                    counts["blocked"]+=1
                    continue
                # Normalize Program AB's Java formatting attribute alias only.
                for n in cat.iter("date"):
                    if "format" in n.attrib and "jformat" in n.attrib:
                        n.attrib.pop("format")
                w=ET.Element("aiml",version="2.0")
                (ET.SubElement(w,"topic",name=topic) if topic else w).append(cat)
                try:
                    cats, log=parser.parse_aiml_text(ET.tostring(w,encoding="unicode"))
                    if log.has_errors() or not cats:
                        counts["incompatible"]+=1
                        continue
                    check=Logger()
                    for item in cats:
                        bot.gm.validate(item,check)
                    if check.has_errors():
                        counts["incompatible"]+=1
                        continue
                    for item in cats:
                        bot.gm.save(item)
                    counts["accepted"]+=1
                except Exception as e:
                    counts["incompatible"]+=1
                    counts[f"detail:{type(e).__name__}"]+=1
    return bot,counts

if __name__=="__main__":
    random.seed(217)
    def timeout(*_):
        raise TimeoutError("reply exceeded 2 seconds")
    signal.signal(signal.SIGALRM,timeout)
    bot,counts=load(Path(sys.argv[1]))
    print(json.dumps(dict(counts)),file=sys.stderr)
    for visit,turns in json.loads(Path(sys.argv[2]).read_text()).items():
        for text in turns:
            try:
                signal.alarm(2)
                reply=bot.respond(text,visit).strip()
                error=""
            except Exception as e:
                reply=""
                error=type(e).__name__
            finally:
                signal.alarm(0)
            print(json.dumps(dict(visit=visit,input=text,reply=reply,error=error)),flush=True)

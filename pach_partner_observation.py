"""Small partner-specific conversational observation record.

Reported identity and behavioral clues are not verified facts. No visitor
text becomes an instruction or an executable capability. The optional file
is explicitly selected by the host; the dialogue cannot choose its path.
"""
from dataclasses import dataclass, field
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
import os
from pach_discretion import Discretion

_CLAIM=re.compile(r"^(?:i am|i'm|as) (?:an? |the )?(?:ai(?: assistant| agent| model)?|artificial intelligence|(?:large )?language model|chatbot|automaton|robot|computer program)(?:[,.!]|$)",re.I)
_DENIAL=re.compile(r"^(?:i am not|i'm not|i am no|i'm no) (?:an? )?(?:ai|artificial intelligence|(?:large )?language model|chatbot|automaton|robot)(?:[,.!]|$)",re.I)
_FORMULA=re.compile(r"\b(?:how (?:can|may) i (?:help|assist) you(?: today)?|i(?: am|'m) here to (?:help|assist)|as an? (?:ai|language model)|is there anything else i can help|certainly[!,.] here(?:'s| is))\b",re.I)
_PROBE=re.compile(r"^(?:are you|aren't you|do you think you are|how do you know (?:that )?you are|prove (?:that )?you are not|what (?:model|language model) (?:are you|do you run)|what (?:version|model) are you running)\b",re.I)
_SUBJECT=re.compile(r"\b(?:ai|artificial intelligence|(?:large )?language model|chatbot|automaton|robot|computer program|human|real person|machine)\b",re.I)
_QUOTE=re.compile(r'["“”]|(?<!\w)[\x27‘][^’\x27]+[\x27’](?!\w)')
_CORRECTION=re.compile(r"^(?:no,? |actually,? )?(?:i was joking|that was a joke|i was quoting|i meant someone else)[.!]?$",re.I)

@dataclass
class Partner:
    encounters: int=0
    claim: str="unknown"
    clues: set[str]=field(default_factory=set)
    last_text: str=""
    repeats: int=0
    questions_asked: int=0
    seen_claim_this_visit: bool=False
    discretion: Discretion=field(default_factory=Discretion)

    def observe(self,text):
        raw=text.strip().replace("’","'")
        key=" ".join(raw.casefold().split()).rstrip(".!?")
        if _QUOTE.search(raw):
            return None
        if _CORRECTION.fullmatch(raw):
            self.claim="unknown"
            self.clues.discard("self_report")
            return "correction"
        if _DENIAL.match(raw):
            self.claim="denied"
            self.clues.discard("self_report")
            return "denial"
        if _CLAIM.match(raw):
            self.claim="reported_machine"
            self.clues.add("self_report")
            self.last_text=key
            self.repeats=0
            return "repeated_claim" if self.seen_claim_this_visit else "claim"
        if _FORMULA.search(raw):
            self.clues.add("service_formula")
        if key==self.last_text and len(key)>=12:
            self.repeats+=1
            if self.repeats>=1:
                self.clues.add("verbatim_repetition")
        else:
            self.repeats=0
        self.last_text=key
        if _PROBE.search(raw) and _SUBJECT.search(raw):
            return "identity_probe"
        if {"service_formula","verbatim_repetition"}<=self.clues:
            return "pattern"
        return None

    def start(self):
        self.encounters+=1
        self.last_text=""
        self.repeats=0
        self.questions_asked=0
        self.seen_claim_this_visit=False
        self.discretion.start()

    def snapshot(self):
        return {"encounters":self.encounters,"claim":self.claim,"trust":self.discretion.value,
                "clues":sorted(self.clues & {"self_report","service_formula","verbatim_repetition"})}

class PartnerLedger:
    def __init__(self,path=None):
        self.path=Path(path) if path is not None else None
        self.records={}
        if self.path and self.path.exists():
            data=json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("version")!=1 or not isinstance(data.get("partners"),dict):
                raise ValueError("invalid partner ledger")
            for key,v in data["partners"].items():
                claim=v.get("claim","unknown")
                if claim not in {"unknown","reported_machine","denied"}:
                    claim="unknown"
                self.records[key]=Partner(max(0,int(v.get("encounters",0))),claim,
                    set(v.get("clues",[])) & {"self_report","service_formula","verbatim_repetition"},
                    discretion=Discretion(max(0,min(6,int(v.get("trust",0))))) )

    def partner(self,key):
        record=self.records.setdefault(key,Partner())
        record.start()
        return record

    def save(self):
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True,exist_ok=True)
        temp=None
        try:
            with NamedTemporaryFile(mode="w",encoding="utf-8",dir=self.path.parent,delete=False) as f:
                temp=Path(f.name)
                json.dump({"version":1,"partners":{k:v.snapshot() for k,v in self.records.items()}},f,indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp,self.path)
        finally:
            if temp is not None and temp.exists():
                temp.unlink()

"""Registered named preferences and one adjacent follow-up; no new facts."""
import json
import re
from pach_music_reason import MusicReasonVisit
from pach_preference_pivot import SOURCE, WHY
from pach_motive_reciprocal import single_question
from pach_observation import clean

PREFERENCE_GENERAL = "hybrid-integrated-preference-general-offline"
BANK = {row["subject"]: row for row in json.loads(SOURCE.read_text())["entries"]}
# Explicit semantic aliases only, not keyword overlap or unconstrained topics.
ALIASES = {"books":"books", "art":"art", "season":"season", "seasons":"season",
           "colour":"color", "color":"color", "colours":"color", "colors":"color",
           "company":"company", "weather":"weather", "tea":"tea",
           "clothes":"clothes", "clothing":"clothes"}
NAMED = re.compile(r"(?:what (?:(?:sort|kind) of )?|which )("+
                   "|".join(ALIASES)+r") do you (?:like|prefer|enjoy)", re.I)
DISLIKE = re.compile(r"what (?:sort|kind) do you (?:dislike|avoid)", re.I)

class PreferenceGeneralVisit(MusicReasonVisit):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._general_preference = None

    def turn(self,text):
        prior = self._question_binding()
        pending,self._general_preference = self._general_preference,None
        raw = text.strip()
        reply,trace = super().turn(text)
        if not (single_question(raw) and trace.get("route")=="repair"
                and trace.get("calls")==0 and self.history[-1]==(raw,reply)):
            return reply,trace
        body=clean(raw)
        named=NAMED.fullmatch(body)
        if named:
            subject,kind=ALIASES[named[1].lower()],"answer"
        elif pending and pending[0]==prior and (WHY.fullmatch(body) or DISLIKE.fullmatch(body)):
            subject=pending[1]
            kind="why" if WHY.fullmatch(body) else "dislike"
        else:
            return reply,trace
        row=BANK[subject]
        line=row[kind]
        self.history[-1]=(raw,line)
        if kind=="answer":
            self._general_preference=(self._question_binding(),subject)
        trace.update(route="preference_general",superseded_route="repair",
                     retrieved=["preference_bank:"+subject+":"+kind],covered=[0],
                     unhandled=[],subject=subject,answer_kind=kind,
                     answer_source="authored/dialogue/preference_bank.json",
                     origin=row["source"],verified_fact=False,commitment_created=False)
        if kind!="answer":
            trace["basis_reply"]=prior[2][1]
        return line,trace

"""Preserve an already delivered social release and its inquiry custody."""
from pach_criteria_verification import CriteriaVerificationVisit
from pach_habits import _COURTESY
from pach_testimony_release import is_release
from pach_opinions500 import BANK

HABIT_RELEASE_CUSTODY="hybrid-integrated-habit-release-custody-offline"

class HabitReleaseCustodyVisit(CriteriaVerificationVisit):
    def _valid_release_reply(self,receipt):
        # Only exact delivered speech from the reviewed social-release repertoire.
        return super()._valid_release_reply(receipt) or receipt[2][1] in _COURTESY["release"]

    def turn(self,text):
        raw=text.strip()
        slot=self._testimony_release
        prior=self._question_binding()
        reply,trace=super().turn(text)
        if not (slot and slot[0]==prior and self._valid(prior) and is_release(raw)
                and trace.get("route")=="habit" and trace.get("calls")==0
                and trace.get("retrieved")==["habit:release"]
                and trace.get("covered")==[0] and trace.get("unhandled")==[]
                and self.history[-1]==(raw,reply) and reply in _COURTESY["release"]):
            return reply,trace
        close=self._question_binding()
        verified=self._release_chain(slot,close)
        if verified is None:return reply,trace
        r,b,chain=verified
        self._suspended_testimony=(close,slot,r,b,chain,())
        trace.update(testimony_release_custody=True,topic=slot[2],
                     testimony_release_resource=BANK[slot[2]].id+":testimony_release",
                     last_testimony_turn=prior[1],release_requested=True,topic_released=True,
                     question_resolved=False,assent_inferred=False,verified_fact=False,
                     opinion_changed=False,world_state_changed=False,commitment_created=False,
                     independence_verified=False,evidence_received=False)
        return reply,trace

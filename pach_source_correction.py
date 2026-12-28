"""Resolve a bounded collision between a source question and correction uptake.

The visitor's embedded clause "what I told you" is not itself a correction.
Only the existing, validated source-status receipt can authorize the response.
"""
from pach_source_intent import SourceIntentVisit, source_intent

SOURCE_CORRECTION = "hybrid-integrated-source-correction-offline"

class SourceCorrectionVisit(SourceIntentVisit):
    def _eligible_source_route(self, raw, trace):
        if super()._eligible_source_route(raw, trace):
            return True
        return (trace.get("route") == "correction_repair"
                and trace.get("correction") == {
                    "visitor_report": None, "direct_request": False}
                and source_intent(raw) == "testimony")

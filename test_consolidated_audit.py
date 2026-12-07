"""Audit the assembled runtime and replay the frozen, failed Mr Bell visit.

Counts distinguish authored behavior from generated archive routes.
This is a regression after development exposure, not independent validation.
"""
import json
from pathlib import Path
import unittest
from collections import Counter
from pach import Individual
from pach_unified import RecollectionVisit
from evaluation.repertoire_inventory import count
from pach_conversation_access import OPEN, FOLLOW
from pach_initiative_cards import CARDS
from pach_visitor_narrative import FRAMES
from pach_narrative_reactions import REACTIONS
from pach_recollection import LINKS
from pach_social_intents import INTENTS
from pach_reviewed_packets import ROWS as PUBLIC_PACKETS
from pach_social_continuations import ROWS as SOCIAL_CONTINUATIONS
from pach_habits import _DIRECT, _DISCLOSE, _REJOINDERS, _COURTESY

ROOT = Path(__file__).resolve().parent

def inventory():
    data = count()
    totals = data["target_10000"]
    extra = {
        "newcomer_open_and_follow": len(OPEN) + len(FOLLOW),
        "access_initiative_actions": len(CARDS)*3,
        "visitor_narrative_open_and_follow": len(FRAMES)*2,
        "meaning_specific_continuations": len(REACTIONS),
        "recollection_associations": len(LINKS)*2,
        "social_intent_families": len(INTENTS),
        "reviewed_packet_open_and_follow": len(PUBLIC_PACKETS)*2,
        "scoped_social_continuations": len(SOCIAL_CONTINUATIONS),
        "habit_direct_disclosure_rejoinders": len(_DIRECT)+len(_DISCLOSE)+len(_REJOINDERS)+len(_COURTESY),
    }
    authored = totals["audited_authored_rule_units"] + sum(extra.values())
    result = dict(authored_rule_entries=authored,
                  archive_narrative_routes=totals["data_conditioned_narrative_routes"],
                  archive_metadata_routes=totals["data_conditioned_metadata_routes"],
                  extra=extra, bank_inventory=data,
                  note="Loaded rule/action entries, not deduplicated utterances or proven reachable behavior. Excludes alternate engines and staged hourly packets.")
    result["combined_inventory"] = authored + result["archive_narrative_routes"] + result["archive_metadata_routes"]
    return result

class ConsolidatedAudit(unittest.TestCase):
    def test_inventory_and_frozen_visit(self):
        print("CONSOLIDATED INVENTORY", json.dumps(inventory(), sort_keys=True))
        source = ROOT / "evaluation/fresh-visit-20261207.jsonl"
        rows = [json.loads(s) for s in source.read_text(encoding="utf-8").splitlines() if s.strip()]
        inputs = [r for r in rows if r.get("arm") == "candidate"]
        self.assertEqual(66, len(inputs))
        visit = RecollectionVisit(Individual(), "Mr. Bell")
        routes = Counter()
        consecutive = longest = 0
        responses = Counter()
        for row in inputs:
            prompt = row["visitor"]
            reply, trace = visit.turn(prompt)
            self.assertEqual(0, trace["calls"])
            routes[trace["route"]] += 1
            responses[reply] += 1
            consecutive = consecutive+1 if trace["route"] == "repair" else 0
            longest = max(longest, consecutive)
            print("CONSOLIDATED TURN", json.dumps(dict(turn=row["turn"],scene=row["scene"],visitor=prompt,pretorius=reply,route=trace["route"]),ensure_ascii=True))
        self.assertEqual(len(inputs), len(visit.history))
        print("CONSOLIDATED RESULT", json.dumps(dict(turns=len(inputs),routes=routes,longest_repair=longest,repeated_exact=sum(n-1 for n in responses.values()))))
        # Report rather than assert quality. A green test is not human-like evidence.

if __name__ == "__main__":
    unittest.main()

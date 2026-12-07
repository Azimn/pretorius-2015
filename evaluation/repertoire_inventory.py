"""Reproducible repository inventory. Units differ; never sum alternate engines."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(p):
    return (ROOT / p).read_text(encoding="utf-8")

def data(p):
    return json.loads(read(p))

def lines(p):
    return [s for s in read(p).splitlines() if s.strip() and not s.startswith("#")]

def count():
    private=data("authored/private_life.json")
    film=data("authored/film_opinions.json")
    old=data("authored/dialogue/donors/pach_legacy.json")
    period=data("authored/period_knowledge.json")
    cs="authored/dialogue/RAWDATA/PRETORIUSREF/"
    packet=data("performance/late_life_packets.json")
    donor=data("authored/dialogue/donors/batch01.json")
    social=data("authored/expanded/social_conversation.json")
    pattern=re.compile(r"^\s*(?:[a-q]|r|s|u|t):\s")
    from pach_private_life import ASSOCIATIONS, REMARKS, STORIES, MOVES
    from pach_archive import count_rules as archive_rules
    from pach_social_repertoire import inventory as social_inventory
    from pach_initiative import inventory as initiative_inventory
    from pach_conversation_graphs import inventory as graph_inventory
    result = {
        "default_python": {
            "opinion_cards": sum(len([s for s in lines(str(p.relative_to(ROOT))) if "|" in s]) for p in (ROOT/"authored/opinions500").glob("0*.txt")),
            "opinion_generalizations":len(lines("authored/opinions500/aliases.tsv")),
            "opinion_rejoinders":len(lines("authored/opinions500/rejoinders.tsv")),
            "opinion_bridges":len(lines("authored/opinions500/bridges.tsv")),
            "film_topics":len(film),
            "film_openings":sum(len(c["openings"]) for c in film),
            "legacy_rules":len(old["rules"]),
            "period_topics":len(period)
        },
        "opt_in_extension": {
            "personal_topics":len(private),
            "personal_input_patterns":sum(len(c["patterns"]) for c in private),
            "personal_spoken_alternatives":sum(len(c["opening"])+len(c["detail"])+len(c["private"]) for c in private),
            "anecdote_families":len(STORIES),
            "topic_associations":len(ASSOCIATIONS),
            "declarative_patterns":len(REMARKS),
            "local_rejoinder_rules":len(MOVES)
        },
        "biography":{"events":len(lines("canon/Pretorius_v12_450_Events_Complete.jsonl"))},
        "archive_recall":archive_rules(),
        "social_repertoire":social_inventory(),
        "initiative":initiative_inventory(),
        "conversation_graphs":graph_inventory(),
        "alternate_or_staged_not_additive": {
            "portable_rivescript_trigger_lines":sum(s.lstrip().startswith("+ ") for s in lines("authored/portable/pretorius.rive")),
            "expanded_chatscript_dialogue_rule_lines":sum(sum(bool(pattern.match(s)) for s in lines(cs+p)) for p in ("topics.top","preferences.top","semantic.top")),
            "expanded_chatscript_control_rule_lines":sum(bool(pattern.match(s)) for s in lines(cs+"control.top")),
            "donor_entries":sum(len(p["entries"]) for p in donor["packets"]),
            "social_entries":sum(len(p["entries"]) for p in social["packets"]),
            "late_life_packet_counts":packet["inventory"]
        }
    }
    # Conservative, explicit accounting of distinct rule units in audited banks.
    # Do not add aliases, surface variants, alternate runtimes, or cue spellings.
    d = result["default_python"]
    p = result["opt_in_extension"]
    a = result["archive_recall"]
    authored = sum(d[k] for k in ("opinion_cards","opinion_rejoinders","opinion_bridges","film_topics","legacy_rules","period_topics")) + sum(p[k] for k in ("personal_topics","topic_associations","local_rejoinder_rules"))
    authored += sum(result["social_repertoire"].values()) + sum(result["initiative"].values()) + sum(result["conversation_graphs"].values())
    narrative = a["event_opening_routes"] + a["event_continuation_routes"]
    metadata = a["event_date_routes"] + a["event_people_routes"] + a["event_place_routes"]
    result["target_10000"] = {"target":10000,"audited_authored_rule_units":authored,"data_conditioned_narrative_routes":narrative,"data_conditioned_metadata_routes":metadata,"combined_inventory_not_qualification":authored+narrative+metadata,"remaining_inventory_units":max(0,10000-authored-narrative-metadata),"note":"Distinct inventoried actions only; inherited Python rules not yet audited are excluded. Metadata routes share generic wording. No claim of independently validated coverage."}
    return result

if __name__=="__main__":
    import sys
    sys.path.insert(0,str(ROOT))
    print(json.dumps(count(),indent=2))

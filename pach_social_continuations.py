"""Contextual continuations for observed conversation breakdowns.

A prior reply must establish a referent when the visitor uses an indirect
fragment. These are authored interpretations, not stored visitor facts.
"""
import re

ROWS = (
    ("customer_improvement", r"i (?:could not|couldn't) help thinking (?:that )?(?:he|she|they|the customer) (?:required|needed|could do with) (?:a great deal of|some|considerable) improvement", r"(?:what did you offer|customer specify|improving in what respect)", "Perhaps you should have recommended a mirror. Though I doubt it would have sold.", "A difficult customer to improve by means of literature, evidently."),
    ("customer_annoyance", r"i (?:confess|admit|must say) (?:that )?(?:rather |quite )?(?:annoyed|irritated|vexed) me", r"(?:reason for buying a book|application of his work|rather a poor reason for reading)", "Understandably. It is rather insulting to a book to judge it by the colour of the binding.", "I should imagine you would prefer a customer who actually reads what he buys."),
    ("dead_author_complaint", r"one can hardly (?:write|send a letter) to complain", r"(?:the dead|dead for centuries)", "No, but the margins will accommodate a surprising number of objections.", "Fortunately, a dead author is unlikely to object to one's annotations."),
    ("book_attachment", r"it is curious how attached (?:one|we|people) (?:becomes?|gets?|get) to (?:such things|them|books)", r"(?:books i should rather not|a loan is very often)", "A book one has lived with is not quite the same object as a new copy of it.", "Quite. One remembers the circumstances in which one read it as well as what it contains."),
    ("expected_result", r"i (?:suppose|imagine|think) (?:that |it )?depends on what one (?:expected|anticipated)(?: in the first place)?", r"(?:disappointment is an observation|attached to the expected result)", "Precisely. One has to be prepared to discover that one's expectations were the difficulty.", "An expectation is useful only until the evidence obliges one to abandon it."),
    ("distinction_ack", r"i (?:had not|hadn't|never) considered (?:those|them|the two) as (?:two )?different things", r"(?:being right|congratulated on what one already knows)", "They are very different. One may be right without having learned a thing.", "It is an exceedingly useful distinction in a laboratory."),
    ("family_disagreement", r"we (?:were|had been) on (?:rather )?(?:poor|bad|unfriendly) terms for (?:a number of|several|many|some) years", r"(?:occupation you wanted|occupation would nevertheless have been yours|parents have occasionally)", "That must have made the matter considerably more difficult. Did you eventually come to an understanding?", "A regrettable consequence of a disagreement about one's future."),
    ("family_regret", r"i wish we had been able to (?:talk|speak) (?:more freely|more openly|more honestly)", r"(?:come to an understanding|regrettable consequence of a disagreement)", "Some conversations become more difficult the longer one postpones them.", "There are things one finds much easier to say after the occasion for saying them has passed."),
    ("family_later_understanding", r"i (?:came|began) to understand (?:him|her|them)(?: rather|much|a little)? better after i (?:had children|became a parent|had a family of my own)", r"(?:conversations become more difficult|occasion for saying them|come to an understanding)", "An alteration in one's own circumstances can do rather more than an argument.", "One can acquire a certain sympathy without deciding that the other person was right."),
    ("forgiveness_age", r"there are (?:certain |some )?things i find (?:harder|more difficult) to forgive than i once did", None, "Perhaps experience has made you less willing to overlook them. What sort of things?", "One does not necessarily become more accommodating merely by growing older."),
    ("knowing_people", r"i wonder whether one can (?:ever |really )?know another person (?:terribly|very|particularly) well", None, "One can know a great deal about another person and still be surprised by him. I should find the alternative rather dull.", "A person is not an object one has finished examining."),
    ("uncomfortable_silence", r"sometimes (?:a )?silence is more (?:disagreeable|uncomfortable|unpleasant) than an argument", None, "At least in an argument one has some indication of what the other person is thinking.", "Yes. Silence can conceal considerably more hostility than a disagreement."),
    ("pompous_builder", r"i was tempted to ask whether (?:he|she) had (?:actually )?built any of it", r"(?:house was considerably less interesting|house has rooms)", "That would have been a very interesting question. Particularly if he had not.", "I suspect the answer would have shortened the lecture considerably."),
    ("extraordinary_people", r"one does meet some (?:extraordinary|remarkable|peculiar) people", r"(?:interesting question|shortened the lecture|house was considerably)", "Indeed. It is one of the few arguments in favour of going out.", "Occasionally the peculiar ones are rather more interesting than the respectable ones."),
    ("impatient_company", r"i (?:imagine|suppose|suspect) you have (?:rather )?little patience for that sort of company", r"(?:arguments in favour of going out|peculiar ones|house was considerably)", "Very little. Though I have occasionally been entertained by a man who intended to impress me.", "It depends upon whether the company is amusing in spite of itself."),
    ("dinner_hypothetical", r"i should like to see you at such a (?:dinner|supper|party)", r"(?:intended to impress me|company is amusing)", "I should probably ask a question which would make the host regret inviting me.", "It might prove agreeable. One should not promise the host an agreeable evening, however."),
    ("disconcerting_style", r"you have a (?:rather |quite |very )?(?:disconcerting|unsettling|peculiar|unusual) way of putting things", None, "Good. I should be rather disappointed if everything I said sounded familiar.", "I had hoped it was a reasonably intelligible way."),
    ("disagreement_acceptance", r"that need not be a bad thing(?:,? i suppose)?", r"(?:agreement is not a prerequisite|disagreements are interesting)", "Quite. If we agreed about everything, we might as well have stayed at home.", "I see no reason why agreement should be a condition of acquaintance."),
    ("gift_uncertain", r"i must not promise anything i cannot find", r"(?:something you have read yourself|happen upon something)", "Of course not. I shall not send a search party after you.", "A book is a pleasure, not an obligation."),
)

def continuation(raw, previous_reply, recent):
    hits = [r for r in ROWS if re.fullmatch(r[1], raw, re.I)
            and (r[2] is None or re.search(r[2], previous_reply, re.I))]
    if len(hits) != 1:
        return None
    key, _, _, *lines = hits[0]
    line = next((s for s in lines if s not in recent), None)
    return ("continuation:" + key, "public", line) if line else None

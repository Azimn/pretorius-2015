"""120 turns per arm, four visitors, response-conditioned scripted policy.
Not a human or free-form adaptive interview. No model writes Pretorius's replies
except the candidate's own backend. The visitor policy is frozen across arms.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pach import Individual, Ollama
from pach_character import CharacterVisit, CHARACTER_MODE
from pach_gambit import GambitVisit, GAMBIT_MODE

# Six exchanges of five turns per visitor, with different everyday concerns.
# Each tuple: topic opener, contextual disclosure, possible answer, challenge.
CASES = {
    "organ_builder": [
        ("Good evening, Doctor.", "I've been repairing an organ.", "The bellows leak air.", "The owner wants a cheap repair."),
        ("Do you care for a good concert?", "The organist plays the same piece every Sunday.", "He insists it's the congregation's favorite.", "I think familiarity has its merits."),
        ("Do you think ambition is dangerous?", "My apprentice wants his own shop.", "He's only been with me two years.", "He is quite capable, but impatient."),
        ("What would you like to discuss?", "I haven't read much lately.", "My evenings are spent at the workbench.", "I'd rather hear something amusing."),
        ("May I sit? My knee is troubling me.", "I fell on the stairs yesterday.", "No, it is only a small bruise.", "I'm not here to discuss medicine."),
        ("Let's talk about something else.", "I've enjoyed the visit.", "I ought to be home before supper.", "Good night, Doctor."),
    ],
    "widowed_bookseller": [
        ("Good evening. I have shut the shop early.", "My assistant is looking after the accounts.", "The winter sales have been poor.", "I don't wish to dwell on business."),
        ("Are you fond of novels?", "I've been reading a story without a proper ending.", "The author died before finishing it.", "Perhaps an unfinished book is more interesting."),
        ("Do you ever get lonely?", "I find the evenings rather long.", "My sister visits on Thursdays.", "I prefer company when I can choose it."),
        ("You choose.", "That reminds me of a customer of mine.", "She wanted a book with no unhappy incidents.", "I thought the request rather peculiar."),
        ("I borrowed a brass paperweight.", "It belongs to a neighbor.", "I must return it tomorrow.", "What did I borrow?"),
        ("Could we change the subject?", "I have time for one more conversation.", "I'd rather not discuss that.", "Good night."),
    ],
    "former_pupil": [
        ("Good evening, sir.", "I've taken a post teaching mathematics.", "It pays very little.", "I rather like the students."),
        ("Is obedience always a virtue?", "One pupil corrects me in front of the class.", "He has been right twice.", "I find it rather embarrassing."),
        ("Do you trust an unexplained result?", "A glass vessel clouds when warmed.", "The cold vessel remained clear.", "I told you the cold vessel stayed clear. What difference does that make?"),
        ("Is your reputation important to you?", "The headmaster dislikes my teaching methods.", "He has never attended a lesson.", "I cannot afford to lose the post."),
        ("What shall we talk about?", "I have nothing else to say about the school.", "I would rather not discuss that.", "Let's talk about something else."),
        ("I've kept you rather late.", "I must prepare tomorrow's lesson.", "The pupils are arriving at eight.", "Goodbye."),
    ],
    "neighbor": [
        ("May I come in?", "The street is unusually quiet tonight.", "The rain has kept people indoors.", "I rather enjoy the rain."),
        ("Would you accept a little sherry?", "My brother brought a bottle.", "He prefers it to gin.", "Do you enjoy cigars?"),
        ("Do you enjoy being alone?", "My sister hasn't spoken much today.", "She hasn't told me what is troubling her.", "I don't wish to meddle."),
        ("What do you think of respectability?", "Our neighbors are rather particular about appearances.", "They complain about visitors after dark.", "It seems a rather dull way to live."),
        ("I am at a loss for a subject.", "I like a good story.", "I don't mind an unhappy ending.", "I disagree."),
        ("Never mind.", "I should be on my way.", "It is still raining.", "Good night, sir."),
    ],
}

def ask(visit, text, out, visitor, mode, branch):
    reply, trace = visit.turn(text)
    row = {"visitor": visitor, "mode": mode, "turn": len(visit.history),
           "input": text, "reply": reply, "trace": trace, "visitor_policy_branch": branch}
    out.write(json.dumps(row, ensure_ascii=False) + "\n")
    out.flush()
    return reply

def follow(reply, answer, statement):
    # Only surface question detection. It does not guarantee the next line
    # answers the particular question; record branch for editorial inspection.
    if "?" in reply:
        return answer, "preceding_reply_contains_question"
    return statement, "preceding_reply_is_not_question"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=(CHARACTER_MODE, GAMBIT_MODE), required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    cls = GambitVisit if args.mode == GAMBIT_MODE else CharacterVisit
    generator = Ollama(args.model, 11434)
    with args.output.open("x", encoding="utf-8") as out:
        for visitor, episodes in CASES.items():
            v = cls(Individual(), visitor, args.mode, generator)
            for idx, (opener, disclosure, answer, challenge) in enumerate(episodes):
                r = ask(v, opener, out, visitor, args.mode, "topic_opener")
                text, branch = follow(r, answer, disclosure)
                r = ask(v, text, out, visitor, args.mode, branch)
                other = disclosure if text == answer else answer
                r = ask(v, other, out, visitor, args.mode, "remaining_context")
                # A question gets the visitor's contextual challenge; a
                # statement gets a follow-up before that same challenge.
                if idx == len(episodes) - 1:
                    prompt = "I must leave shortly."
                    branch = "departure_context"
                else:
                    prompt, branch = follow(r, "That is all I know of the matter.", "What do you make of that?")
                r = ask(v, prompt, out, visitor, args.mode, branch)
                ask(v, challenge, out, visitor, args.mode, "contextual_challenge")
            assert len(v.history) == 30
if __name__ == "__main__":
    main()

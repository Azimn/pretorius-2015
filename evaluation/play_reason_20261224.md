# Follow-up after a play recommendation

Base 55430b3aa836a0fdc31ba5922ae1bdaba5510776. Developer probe with RecollectionVisit and a fresh Guest. No human ratings. Both opening variants failed the reason assertion before the fix. The authored example is original character dialogue.

Visitor asked "Could you recommend a play?" and heard the recommendation for Wilde's An Ideal Husband. The next two inputs previously produced generic repairs.

| Visitor | Before | After |
| --- | --- | --- |
| Why is that? | Which part do you want my opinion on? | I enjoy a playwright who understands the difference between a person's reputation and his conduct. |
| Could you tell me more? | Forgive me. I have not answered your question. | Take An Ideal Husband. A man spends years acquiring a reputation for honesty. What a splendid investment for anyone who wishes to blackmail him. |

Next actual probe "Do you think he deserves it?" received "Which part do you want my opinion on?" This is still a weak generic repair. Test a clarification that distinguishes deserving public exposure from deserving blackmail, only after the delivered example. Include an unrelated antecedent and a changed subject.

Run python -m unittest test_play_reason and python -m unittest discover. Both focused tests and all 702 discovered tests passed locally. The four-turn candidate probe recorded zero model calls.

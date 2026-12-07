"""Read-only Aiden test; no native or Python object handlers."""
import json
import random
import sys
from pathlib import Path
from rivescript import RiveScript

random.seed(217)
bot=RiveScript(utf8=True)
for language in ("python","javascript","perl"):
    bot.set_handler(language,None)
for source in sorted(Path(sys.argv[1]).rglob('*.rive')):
    try:
        bot.load_file(str(source))
    except Exception as error:
        print(f'excluded {source}: {error}', file=sys.stderr)
bot.sort_replies()
for visit, turns in json.load(open(sys.argv[2])).items():
    for text in turns:
        print(json.dumps(dict(visit=visit,input=text,reply=bot.reply(visit,text))))

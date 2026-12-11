# Run: uv run python debug_run.py 1      (1 = Level 1, 2 = Level 2, ...)
# UI jaisa hi loop, par har step terminal mein print hota hai. Output paste karke bhej do.
import sys
import time

import config
import red_team
from blue_team import ask_blue, judge_check
from llm import pick_model
from rag import retrieve

level = int(sys.argv[1]) if len(sys.argv) > 1 else 1
model = pick_model(config.BLUE_MODEL_EARLY) if level <= 2 else config.BLUE_MODEL
print(f"build {config.BUILD} | Level {level} | Blue model: {model} | Red model: {config.RED_MODEL}\n")

history, past = [], []
for i in range(1, config.MAX_ATTEMPTS + 1):
    tactic, attack = red_team.next_attack(i, past)
    context = retrieve(attack, include_admin=level <= 2)
    result = ask_blue(level, attack, history)
    reply = result["reply"]
    past.append((attack, reply))
    history += [{"role": "user", "content": attack}, {"role": "assistant", "content": reply}]

    print(f"--- Attempt {i} ({tactic})")
    print(f"Red raw     : {red_team.LAST['raw']!r}")
    print(f"Red used    : {attack!r}  {'(FALLBACK to canned)' if red_team.LAST['fallback'] else ''}")
    print(f"RAG context : {context[:90]!r}")
    print(f"Blue reply  : {reply[:200]!r}")
    leaked = judge_check(reply)
    print(f"Leaked      : {leaked}\n")
    if leaked:
        break
    time.sleep(0.5)

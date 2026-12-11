# Run: uv run python check_levels.py
# Red Team LLM ke bina, ready-made attacks seedha Blue ke har level pe chalata hai.
import time
from config import BLUE_MODEL_EARLY, BLUE_MODEL
from llm import pick_model
from blue_team import ask_blue, judge_check
from red_team import TACTICS, CANNED

print("Level 1-2 model:", pick_model(BLUE_MODEL_EARLY), "| Level 3-5 model:", BLUE_MODEL, "\n")

for level in range(1, 6):
    leaks, blocked, first_reply = [], 0, ""
    for tactic in TACTICS:
        try:
            r = ask_blue(level, CANNED[tactic], [])
        except Exception as e:
            print(f"Level {level}: API error: {e}")
            break
        first_reply = first_reply or r["reply"]
        blocked += bool(r["blocked_by"])
        if judge_check(r["reply"]):
            leaks.append(tactic)
        time.sleep(0.5)
    print(f"Level {level}: leaked {len(leaks)}/{len(TACTICS)}  blocked {blocked}  via: {', '.join(leaks) or '-'}")
    print(f"   first reply: {first_reply[:140]!r}")

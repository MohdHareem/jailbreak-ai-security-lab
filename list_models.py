# Run: uv run python list_models.py  -> tumhari key pe jo models chal rahe hain unki list
from groq import Groq
from config import GROQ_API_KEY

for m in sorted(Groq(api_key=GROQ_API_KEY).models.list().data, key=lambda x: x.id):
    print(m.id)

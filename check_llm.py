import os
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()
c = OpenAI(base_url="https://hack-contest.hse-hack-club.ru/v1", api_key=os.environ["TEAM_API_KEY"])
r = c.chat.completions.create(model="Qwen/Qwen3-Coder-Next",
    messages=[{"role": "user", "content": "Ответь одним словом: работает?"}], max_tokens=16)
print(r.choices[0].message.content, r.usage)
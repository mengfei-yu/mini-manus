import os
import dotenv
import requests

dotenv.load_dotenv()

with requests.request(
    "POST",
    "https://api.siliconflow.cn/v1/chat/completions",
    headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {os.getenv('DEEPSEEK_API_KEY')}",
    },
    json={
        "model": "deepseek-ai/DeepSeek-V3.2",
        "messages": [
            {"role": "user", "content": "你好，你是?"},
        ],
        "stream": True,
    },
) as resp:
    for line in resp.iter_lines(decode_unicode=True):
        if line:
            if line.startswith("data: "):
                data = line.lstrip("data: ").strip()
                print(data)
               
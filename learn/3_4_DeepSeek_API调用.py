import os
import dotenv
import requests

dotenv.load_dotenv()

response = requests.request(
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
        "stream": False,
    },
)

print(response.json())
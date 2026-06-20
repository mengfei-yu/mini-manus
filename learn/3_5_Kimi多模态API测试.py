import base64
import os
import dotenv
import requests

dotenv.load_dotenv()

image_path = "./resources/v2-10c7ccd7a296b899181d34af265136c0_1440w.jpg"

with open(image_path, "rb") as f:
    image_data = f.read()

# 使用python标准的base64.b64encode函数将图片转为base64编码
image_url = "data:image/png;base64," + base64.b64encode(image_data).decode("utf-8")


response = requests.request(
    "POST",
    "https://api.siliconflow.cn/v1/chat/completions",
    headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {os.getenv('DEEPSEEK_API_KEY')}",
    },
    json={
        "model": "Pro/moonshotai/Kimi-K2.5",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "请描述下这张图片，这张图片所在位置是哪里？",
                    },
                    {"type": "image_url", "image_url": image_url},
                ],
            },
        ],
        "stream": False,
    },
)

print(response.json())

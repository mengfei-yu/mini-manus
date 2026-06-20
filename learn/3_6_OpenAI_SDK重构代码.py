import dotenv
from openai import OpenAI

dotenv.load_dotenv()

client = OpenAI()

response = client.chat.completions.create(
    model="Pro/moonshotai/Kimi-K2.5",
    messages=[
        {"role": "user", "content": "你好，你是?"},
    ],
)

print("全部内容：", response)
print("推理内容：", response.choices[0].message.reasoning_content)
print("最终答案：", response.choices[0].message.content)
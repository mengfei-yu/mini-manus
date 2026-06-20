import dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
import re
import json


dotenv.load_dotenv()

class SpliTask(BaseModel):
    task_count: int = Field(..., gt=0, le=10, description="拆分的子任务总数")
    tasks: list[str] = Field(..., description="子任务列表")


client = OpenAI()

system_prompt = """"用户将提问一个问题, 请拆解这个问题为多个串联的小任务,拆解的小任务数量不超过10个, 你可以使用任何假设工具,LLM,代码等. 
并以json格式输出,其中task_count字段代表任务的总数,tasks为拆分的任务数组(tasks数组内的每个元素都是一个字符串,有顺序,不能重复)

示例输入:
今天上海的天气怎么样?

示例输出:
{
    "task_count": 3,
    "tasks": [
        "调用浏览器搜索今天的时间",
        "调用浏览器搜索上海的天气",
        "综合搜索的结果/内容调用LLM整理答案并回复用户"
    ]
}

"""

while True:
    user_prompt = input("请输入你的问题：").strip()
    if user_prompt.lower() == "exit":
        break

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    response = client.chat.completions.create(
        model="MiniMax-M2.7",
        messages=messages,
        response_format={"type": "json_object"}
    )
    print("response")
    print(response)

    print("---------------------------------------------------------------------------------------------------------")
    print(response.choices[0].message.content)

    # 清理LLM返回的内容，提取纯JSON
    content = response.choices[0].message.content
    
    # 1. 移除 <think> 标签及其内容
    content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
    
    # 2. 移除 Markdown 代码块标记
    content = re.sub(r'```json\s*', '', content)
    content = re.sub(r'```\s*', '', content)
    
    # 3. 去除首尾空白
    content = content.strip()
    
    print(f"\n清理后的JSON内容:\n{content}\n")

    split_task = SpliTask.model_validate_json(content)
    print("拆解任务数:", split_task.task_count)
    print("拆解任务列表:", split_task.tasks)

    print("="*80)
    for idx, task in enumerate(split_task.tasks):
        print(f"{str(idx + 1).zfill(2)}: {task}")

    print("="*80)
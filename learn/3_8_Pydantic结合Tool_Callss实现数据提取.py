from openai import OpenAI
from pydantic import BaseModel, EmailStr, Field

import dotenv

dotenv.load_dotenv()


class UserInfo(BaseModel):
    """传递用户信息进行数据提取&处理,覆盖name,age,email"""
    name: str = Field(..., description="用户姓名")
    age: int = Field(..., gt=0, description="用户年龄,必须是正整数")
    email: EmailStr = Field(..., description="用户邮箱,必须是邮箱格式")


client = OpenAI()

response = client.chat.completions.create(
    model="MiniMax-M2.7",
    messages = [
        {"role": "user", "content": "我叫汤森, 18岁, 我的联系方式是tangsen@gmail.com"},
    ],
    tools=[
        {
            "type": "function",
            "function": {
                "name": UserInfo.__name__,
                "description": UserInfo.__doc__,
                "parameters": UserInfo.model_json_schema(),
            }
        }
    ],
    tool_choice={
        "type" : "function",
        "function": {
            "name": UserInfo.__name__,
        }
    }
)

user_info = UserInfo.model_validate_json(response.choices[0].message.tool_calls[0].function.arguments) 
print(user_info)
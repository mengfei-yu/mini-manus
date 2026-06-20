
from pydantic import BaseModel, EmailStr, Field


class UserInfo(BaseModel):
    """传入用户的信息进行数据提取&处理，覆盖name,age,email等属性"""
    name: str = Field(..., description="用户名")
    age: int = Field(..., description="用户年龄")
    email: EmailStr = Field(..., description="用户邮箱")



# 假设这个从Tool Calls的arguments中获取的字符串
json_string = '{"name": "张三", "age": 18, "email": "zhangsan@example.com"}' 

# Pydantic的优雅之道

try:
    user = UserInfo.model_validate_json(json_string)

    # 得到一个真正的Python对象， 而不是字典
    print(f"解析成功，用户名：{user.name}")
    print(f"解析成功，用户年龄：{user.age}")
    print(f"解析成功，用户邮箱：{user.email}")
    print(user)
except Exception as e:
    print(f"解析失败，请检查输入的字符串是否正确，错误信息：{e}")


# 让我们是是是错误数据
invalid_json_string = '{"name": "张三", "age": 18, "email": "zhangsan"}'
try:
    user = UserInfo.model_validate_json(invalid_json_string)
except Exception as e:
    print(f"解析失败，请检查输入的JSON字符串是否正确，错误信息：{e}")

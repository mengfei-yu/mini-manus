# 定义分组元数据
from typing import List

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel


tags_metadata = [
    {
        "name": "用户相关",
        "description": "包含 **用户注册,登录,查询** 等接口.",
    },
    {
        "name": "订单相关",
        "description": "订单的增删改查接口, 可以用于订单管理",
        "externalDocs": {
            "description": "更多关于订单接口的信息",
            "url": "",
        },
    }
]

# 初始化FastAPI

app = FastAPI(
    title="我的API文档",
    description="一个 FastAPI 的示例项目",
    version="0.1.0",
    openapi_tags=tags_metadata,
)

# 定义数据模型
class User(BaseModel):
    id: str
    name: str

class Order(BaseModel):
    id: str
    item: str
    price: str

# 用户相关路由
user_router = APIRouter(
    prefix="/users",
    tags=["用户相关"],
)

@user_router.get("/", response_model=List[User], summary="获取用户列表", description="分页获取系统的用户列表")
async def get_users():
    return [
        User(id="1", name="张三"),
        User(id="2", name="李四"),
    ]

@user_router.post("/", response_model=User, summary="创建新用户", description="提交用户信息, 创建一个新用户")
async def create_user(user: User):
    return user


# 订单相关路由
order_router = APIRouter(
    prefix="/orders",
    tags=["订单相关"],
)
@order_router.post("/", response_model=Order, summary="创建订单", description="根据传入的订单信息创建订单")
async def create_order(order: Order):
    return order


# 注册路由
app.include_router(user_router)
app.include_router(order_router)
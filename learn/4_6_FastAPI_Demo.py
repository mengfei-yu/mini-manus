from typing import Union

from fastapi import FastAPI

# 1. 创建一个FastAPI实例
app = FastAPI()


@app.get("/")
async def root():
    """
    根路径处理函数
    
    处理GET请求到根路径"/",返回欢迎消息。
    
    Returns:
        dict: 包含欢迎消息的字典,格式为 {"message": "Hello World"}
    """
    return {"message": "Hello World"}

@app.get("/apps/{app_id}")
async def get_app(app_id: int, q: Union[str, None] = None):
    """
    获取应用信息处理函数
    
    处理GET请求到"/apps/{app_id}"路径,根据应用ID返回应用信息。
    
    Args:
        app_id (int): 应用的唯一标识ID
        q (Union[str, None], optional): 可选的查询参数,用于过滤或搜索
    
    Returns:
        dict: 包含应用ID和查询参数的字典,格式为 {"app_id": int, "q": str or None}
    """
    return {"app_id": app_id, "q": q}

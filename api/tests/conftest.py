from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    """
    创建一个可供所有测试用例使用的 TestClient 客户端
    scope="session" 表示这个 fixture 在整个测试期间只会实例化一次, 提高效率
    :return: TestClient
    """
    with TestClient(app) as c:
        yield c

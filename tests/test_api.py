import pytest
from fastapi.testclient import TestClient

from api import app, get_db_path
from db import init_db


@pytest.fixture
def client(tmp_path):
    # テスト用のデータベースファイルのパスを作成する
    db_path = tmp_path/"test.db"
    # データベースを初期化する
    init_db(db_path)
    # get_db_path関数をモックして、テスト用のデータベースファイルのパスを返すようにする
    app.dependency_overrides[get_db_path] = lambda: db_path
    # TestClientを作成して返す
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_memos_empty(client):
    response = client.get("/memos")
    assert response.status_code == 200
    assert response.json() == []


def test_post_memo_one(client):
    response = client.post("/memos", json={"content": "牛乳を買う"})
    assert response.status_code == 201
    memo = response.json()
    assert memo["id"] == 1
    assert memo["content"] == "牛乳を買う"
    assert "created_at" in memo


def test_post_get_memos(client):
    response = client.post("/memos", json={"content": "牛乳を買う"})
    assert response.status_code == 201
    response = client.get("/memos")
    assert response.status_code == 200
    memos = response.json()
    assert len(memos) == 1
    assert memos[0]["id"] == 1
    assert memos[0]["content"] == "牛乳を買う"
    assert "created_at" in memos[0]


def test_post_memos_twice(client):
    response = client.post("/memos", json={"content": "牛乳を買う"})
    assert response.status_code == 201
    memo = response.json()
    assert memo["id"] == 1
    assert memo["content"] == "牛乳を買う"
    assert "created_at" in memo
    response = client.post("/memos", json={"content": "卵を買う"})
    assert response.status_code == 201
    memo = response.json()
    assert memo["id"] == 2
    assert memo["content"] == "卵を買う"
    assert "created_at" in memo


def test_post_memo_trimmed_content(client):
    response = client.post("/memos", json={"content": "　牛乳を買う "})
    assert response.status_code == 201
    memo = response.json()
    assert memo["id"] == 1
    assert memo["content"] == "牛乳を買う"
    assert "created_at" in memo


def test_post_memo_empty_content(client):
    response = client.post("/memos", json={"content": "　"})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["type"] == "value_error"
    assert error["loc"] == ["body", "content"]
    response = client.get("/memos")
    assert response.json() == []


def test_post_memo_too_long_content(client):
    response = client.post("/memos", json={"content": "a" * 201})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["type"] == "string_too_long"
    assert error["loc"] == ["body", "content"]
    response = client.get("/memos")
    assert response.json() == []

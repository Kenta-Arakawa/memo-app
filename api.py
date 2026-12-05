from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field, field_validator

from db import init_db, add_memo, list_memos


class MemoResponse(BaseModel):
    id: int
    content: str
    created_at: str

class MemoCreate(BaseModel):
    content: str = Field(max_length=200)

    @field_validator("content")
    @classmethod
    def check_content(cls, value):
        stripped_value = value.strip()
        if stripped_value == "":
            raise ValueError("メモの内容が空です。追加できません。")
        if "\n" in stripped_value or "\r" in stripped_value:
            raise ValueError("メモの内容に改行は含められません。")
        return stripped_value


DB_PATH = "memo.db"


app = FastAPI()


def get_db_path():
    # 1. init_dbで表がなければ作る
    init_db(DB_PATH)
    # 2. DB_PATHを返す
    return DB_PATH


@app.get("/memos", response_model=list[MemoResponse])
def read_memos(db_path: str = Depends(get_db_path)):
    return list_memos(db_path)


@app.post("/memos", status_code=201, response_model=MemoResponse)
def create_memo(memo: MemoCreate, db_path: str = Depends(get_db_path)):
    return add_memo(db_path, memo.content)


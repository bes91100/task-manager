from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text
from common import Base, create_app, register_crud

class Comment(Base):
    __tablename__ = 'comments'
    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text)
    task_id = Column(Integer)
    user_id = Column(Integer)

class CommentBase(BaseModel):
    text: str
    task_id: int
    user_id: int

class CommentOut(CommentBase):
    id: int

    class Config:
        from_attributes = True

app = create_app('comments')
register_crud(app, 'comments', Comment, CommentBase, CommentOut, [('task_id', 'tasks'), ('user_id', 'users')], [])

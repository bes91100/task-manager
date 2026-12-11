from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text
from common import Base, create_app, register_crud

class Tag(Base):
    __tablename__ = 'tags'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)

class TagBase(BaseModel):
    name: str

class TagOut(TagBase):
    id: int

    class Config:
        from_attributes = True

app = create_app('tags')
register_crud(app, 'tags', Tag, TagBase, TagOut, [], [])

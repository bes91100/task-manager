from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text
from common import Base, create_app, register_crud

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)

class UserBase(BaseModel):
    username: str
    email: str

class UserOut(UserBase):
    id: int

    class Config:
        from_attributes = True

app = create_app('users')
register_crud(app, 'users', User, UserBase, UserOut, [], [('projects', 'owner_id'), ('comments', 'user_id')])

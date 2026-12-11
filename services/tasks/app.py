from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text
from common import Base, create_app, register_crud

class Task(Base):
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    status = Column(String, default='todo')
    project_id = Column(Integer)

class TaskBase(BaseModel):
    title: str
    status: Optional[str] = 'todo'
    project_id: int

class TaskOut(TaskBase):
    id: int

    class Config:
        from_attributes = True

app = create_app('tasks')
register_crud(app, 'tasks', Task, TaskBase, TaskOut, [('project_id', 'projects')], [('comments', 'task_id')])

from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Text
from common import Base, create_app, register_crud

class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text)
    owner_id = Column(Integer)

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    owner_id: int

class ProjectOut(ProjectBase):
    id: int

    class Config:
        from_attributes = True

app = create_app('projects')
register_crud(app, 'projects', Project, ProjectBase, ProjectOut, [('owner_id', 'users')], [('tasks', 'project_id')])

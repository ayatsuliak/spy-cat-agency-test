from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from enum import Enum

class Cat(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    years_experience: int
    breed: str
    salary: float

    mission: Optional["Mission"] = Relationship(back_populates="cat")

class Mission(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    assigned_cat_id: Optional[int] = Field(default=None, foreign_key="cat.id")
    completed: bool = Field(default=False)

    cat: Optional[Cat] = Relationship(back_populates="mission")
    targets: List["Target"] = Relationship(back_populates="mission")

class Target(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_id: int = Field(foreign_key="mission.id")
    name: str
    country: str
    notes: str = ""
    completed: bool = Field(default=False)

    mission: Optional[Mission] = Relationship(back_populates="targets")

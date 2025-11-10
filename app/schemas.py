from typing import List, Optional
from pydantic import BaseModel, Field, validator

class CatCreate(BaseModel):
    name: str
    years_experience: int = Field(..., ge=0)
    breed: str
    salary: float = Field(..., ge=0)

class CatUpdate(BaseModel):
    salary: float = Field(..., ge=0)

class CatRead(BaseModel):
    id: int
    name: str
    years_experience: int
    breed: str
    salary: float

    class Config:
        orm_mode = True

class TargetCreate(BaseModel):
    name: str
    country: str
    notes: Optional[str] = ""
    completed: Optional[bool] = False

class TargetRead(BaseModel):
    id: int
    name: str
    country: str
    notes: str
    completed: bool

    class Config:
        orm_mode = True

class MissionCreate(BaseModel):
    name: str
    targets: List[TargetCreate]

    @validator("targets")
    def targets_count(cls, v):
        if not (1 <= len(v) <= 3):
            raise ValueError("mission must have between 1 and 3 targets")
        return v

class MissionAssign(BaseModel):
    cat_id: int

class MissionRead(BaseModel):
    id: int
    name: str
    assigned_cat_id: Optional[int]
    completed: bool
    targets: List[TargetRead] = []

    class Config:
        orm_mode = True

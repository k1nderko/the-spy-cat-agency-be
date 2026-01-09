from pydantic import BaseModel, Field, field_validator
from typing import List, Optional


class CatBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    years_of_experience: int = Field(..., ge=0)
    breed: str = Field(..., min_length=1)
    salary: float = Field(..., gt=0)


class CatCreate(CatBase):
    pass


class CatUpdate(BaseModel):
    salary: float = Field(..., gt=0)


class CatResponse(CatBase):
    id: int
    
    class Config:
        from_attributes = True


class TargetBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    country: str = Field(..., min_length=1, max_length=100)


class TargetCreate(TargetBase):
    pass


class TargetUpdate(BaseModel):
    notes: Optional[str] = Field(None, max_length=5000)
    is_completed: Optional[bool] = None


class TargetResponse(TargetBase):
    id: int
    mission_id: int
    notes: str
    is_completed: bool
    
    class Config:
        from_attributes = True


class MissionBase(BaseModel):
    pass


class MissionCreate(BaseModel):
    targets: List[TargetCreate] = Field(..., min_length=1, max_length=3)
    
    @field_validator('targets')
    @classmethod
    def validate_targets_count(cls, v):
        if len(v) < 1 or len(v) > 3:
            raise ValueError('Mission must have between 1 and 3 targets')
        return v


class MissionAssign(BaseModel):
    cat_id: int = Field(..., gt=0)


class MissionResponse(BaseModel):
    id: int
    cat_id: Optional[int]
    is_completed: bool
    targets: List[TargetResponse]
    cat: Optional[CatResponse] = None
    
    class Config:
        from_attributes = True


class MissionListResponse(BaseModel):
    id: int
    cat_id: Optional[int]
    is_completed: bool
    targets: List[TargetResponse]
    
    class Config:
        from_attributes = True

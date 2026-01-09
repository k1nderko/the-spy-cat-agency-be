from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app.models import Mission, Target, Cat
from app.schemas import (
    MissionCreate, MissionAssign, MissionResponse, 
    MissionListResponse, TargetUpdate
)

router = APIRouter(prefix="/missions", tags=["Missions"])


@router.post("/", response_model=MissionResponse, status_code=status.HTTP_201_CREATED)
def create_mission(mission: MissionCreate, db: Session = Depends(get_db)):
    """Create a new mission with targets"""
    db_mission = Mission()
    db.add(db_mission)
    db.flush()
    
    for target_data in mission.targets:
        db_target = Target(
            mission_id=db_mission.id,
            name=target_data.name,
            country=target_data.country,
            notes="",
            is_completed=False
        )
        db.add(db_target)
    
    db.commit()
    db_mission = db.query(Mission).options(
        joinedload(Mission.targets),
        joinedload(Mission.cat)
    ).filter(Mission.id == db_mission.id).first()
    return db_mission


@router.get("/", response_model=List[MissionListResponse])
def list_missions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all missions"""
    missions = db.query(Mission).options(
        joinedload(Mission.targets)
    ).offset(skip).limit(limit).all()
    return missions


@router.get("/{mission_id}", response_model=MissionResponse)
def get_mission(mission_id: int, db: Session = Depends(get_db)):
    """Get a single mission by ID"""
    mission = db.query(Mission).options(
        joinedload(Mission.targets),
        joinedload(Mission.cat)
    ).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    return mission


@router.post("/{mission_id}/assign", response_model=MissionResponse)
def assign_cat_to_mission(mission_id: int, assignment: MissionAssign, db: Session = Depends(get_db)):
    """Assign a cat to a mission"""
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    
    if mission.cat_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mission {mission_id} is already assigned to cat {mission.cat_id}"
        )
    
    cat = db.query(Cat).filter(Cat.id == assignment.cat_id).first()
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cat with id {assignment.cat_id} not found"
        )
    
    if cat.mission:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cat {assignment.cat_id} already has an active mission"
        )
    
    mission.cat_id = assignment.cat_id
    db.commit()
    db.refresh(mission)
    mission = db.query(Mission).options(
        joinedload(Mission.targets),
        joinedload(Mission.cat)
    ).filter(Mission.id == mission_id).first()
    return mission


@router.patch("/{mission_id}/targets/{target_id}", response_model=MissionResponse)
def update_target(
    mission_id: int, 
    target_id: int, 
    target_update: TargetUpdate, 
    db: Session = Depends(get_db)
):
    """Update a target (notes or completion status)"""
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    
    target = db.query(Target).filter(
        Target.id == target_id,
        Target.mission_id == mission_id
    ).first()
    
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target with id {target_id} not found in mission {mission_id}"
        )
    
    if target_update.notes is not None:
        if target.is_completed or mission.is_completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot update notes: target or mission is already completed"
            )
        target.notes = target_update.notes
    
    if target_update.is_completed is not None:
        target.is_completed = target_update.is_completed
    
    db.commit()
    db.refresh(mission)
    
    all_targets_completed = all(t.is_completed for t in mission.targets)
    if all_targets_completed and not mission.is_completed:
        mission.is_completed = True
        db.commit()
    
    mission = db.query(Mission).options(
        joinedload(Mission.targets),
        joinedload(Mission.cat)
    ).filter(Mission.id == mission_id).first()
    return mission


@router.delete("/{mission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mission(mission_id: int, db: Session = Depends(get_db)):
    """Delete a mission (only if not assigned to a cat)"""
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    
    if mission.cat_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete mission {mission_id} because it is assigned to cat {mission.cat_id}"
        )
    
    db.delete(mission)
    db.commit()
    return None

from sqlmodel import Session, select
from . import models, schemas
from .db import engine
from typing import List, Optional
import requests

CAT_API_BREEDS = "https://api.thecatapi.com/v1/breeds"

def validate_breed(breed: str) -> bool:
    """
    Validate breed through TheCatAPI.
    For speed we fetch list once per call. In prod cache it.
    """
    try:
        resp = requests.get(CAT_API_BREEDS, timeout=5)
        resp.raise_for_status()
        breeds = resp.json()
        names = {b.get("name").lower() for b in breeds if b.get("name")}
        return breed.lower() in names
    except Exception:
        return False

# Cats
def create_cat(session: Session, cat_in: schemas.CatCreate) -> models.Cat:
    if not validate_breed(cat_in.breed):
        raise ValueError("Invalid breed (not found in TheCatAPI).")
    cat = models.Cat.from_orm(cat_in)
    session.add(cat)
    session.commit()
    session.refresh(cat)
    return cat

def get_cat(session: Session, cat_id: int) -> Optional[models.Cat]:
    return session.get(models.Cat, cat_id)

def list_cats(session: Session) -> List[models.Cat]:
    return session.exec(select(models.Cat)).all()

def delete_cat(session: Session, cat_id: int):
    c = session.get(models.Cat, cat_id)
    if not c:
        return False
    if c.mission:
        raise ValueError("Cannot delete a cat assigned to mission.")
    session.delete(c)
    session.commit()
    return True

def update_cat_salary(session: Session, cat_id: int, salary: float) -> models.Cat:
    c = session.get(models.Cat, cat_id)
    if not c:
        return None
    c.salary = salary
    session.add(c)
    session.commit()
    session.refresh(c)
    return c

# Missions and Targets
def create_mission_with_targets(session: Session, mission_in: schemas.MissionCreate) -> models.Mission:
    mission = models.Mission(name=mission_in.name)
    session.add(mission)
    session.commit()

    for t in mission_in.targets:
        target = models.Target(mission_id=mission.id, name=t.name, country=t.country, notes=t.notes or "", completed=t.completed)
        session.add(target)
    session.commit()
    session.refresh(mission)
    return mission

def get_mission(session: Session, mission_id: int) -> Optional[models.Mission]:
    return session.get(models.Mission, mission_id)

def list_missions(session: Session) -> List[models.Mission]:
    return session.exec(select(models.Mission)).all()

def delete_mission(session: Session, mission_id: int):
    m = session.get(models.Mission, mission_id)
    if not m:
        return False
    if m.assigned_cat_id is not None:
        raise ValueError("Cannot delete a mission assigned to a cat.")

    targets = session.exec(select(models.Target).where(models.Target.mission_id == m.id)).all()
    for t in targets:
        session.delete(t)
    session.delete(m)
    session.commit()
    return True

def assign_cat_to_mission(session: Session, mission_id: int, cat_id: int) -> models.Mission:
    mission = session.get(models.Mission, mission_id)
    cat = session.get(models.Cat, cat_id)
    if not mission or not cat:
        raise ValueError("mission or cat not found")

    other_mission = session.exec(select(models.Mission).where(models.Mission.assigned_cat_id == cat_id)).first()
    if other_mission and other_mission.id != mission_id:
        raise ValueError("Cat is already assigned to another mission.")
    mission.assigned_cat_id = cat_id
    session.add(mission)
    session.commit()
    session.refresh(mission)
    return mission

def update_target_notes(session: Session, target_id: int, new_notes: str) -> models.Target:
    target = session.get(models.Target, target_id)
    if not target:
        raise ValueError("Target not found")
    mission = session.get(models.Mission, target.mission_id)
    if target.completed or mission.completed:
        raise ValueError("Cannot update notes: target or mission is completed.")
    target.notes = new_notes
    session.add(target)
    session.commit()
    session.refresh(target)
    return target

def mark_target_completed(session: Session, target_id: int) -> models.Target:
    target = session.get(models.Target, target_id)
    if not target:
        raise ValueError("Target not found")
    if target.completed:
        return target
    target.completed = True
    session.add(target)
    session.commit()

    mission = session.get(models.Mission, target.mission_id)
    targets = session.exec(select(models.Target).where(models.Target.mission_id == mission.id)).all()
    if all(t.completed for t in targets):
        mission.completed = True
        session.add(mission)
        session.commit()
    session.refresh(target)
    return target

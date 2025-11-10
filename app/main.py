from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Session, select
from . import db, models, schemas, crud
from .db import get_session, create_db_and_tables

app = FastAPI(title="Spy Cat Agency API")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# --- Cats ---
@app.post("/cats/", response_model=schemas.CatRead, status_code=201)
def create_cat(cat_in: schemas.CatCreate, session: Session = Depends(get_session)):
    try:
        cat = crud.create_cat(session, cat_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return cat

@app.get("/cats/", response_model=list[schemas.CatRead])
def list_cats(session: Session = Depends(get_session)):
    return crud.list_cats(session)

@app.get("/cats/{cat_id}", response_model=schemas.CatRead)
def get_cat(cat_id: int, session: Session = Depends(get_session)):
    c = crud.get_cat(session, cat_id)
    if not c:
        raise HTTPException(status_code=404, detail="Cat not found")
    return c

@app.patch("/cats/{cat_id}", response_model=schemas.CatRead)
def update_cat_salary(cat_id: int, cat_upd: schemas.CatUpdate, session: Session = Depends(get_session)):
    c = crud.update_cat_salary(session, cat_id, cat_upd.salary)
    if not c:
        raise HTTPException(status_code=404, detail="Cat not found")
    return c

@app.delete("/cats/{cat_id}", status_code=204)
def delete_cat(cat_id: int, session: Session = Depends(get_session)):
    try:
        ok = crud.delete_cat(session, cat_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not ok:
        raise HTTPException(status_code=404, detail="Cat not found")
    return

# --- Missions ---
@app.post("/missions/", status_code=201, response_model=schemas.MissionRead)
def create_mission(mission_in: schemas.MissionCreate, session: Session = Depends(get_session)):
    try:
        mission = crud.create_mission_with_targets(session, mission_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return mission

@app.get("/missions/", response_model=list[schemas.MissionRead])
def list_missions(session: Session = Depends(get_session)):
    missions = session.exec(select(models.Mission)).all()
    return missions

@app.get("/missions/{mission_id}", response_model=schemas.MissionRead)
def get_mission(mission_id: int, session: Session = Depends(get_session)):
    m = crud.get_mission(session, mission_id)
    if not m:
        raise HTTPException(status_code=404, detail="Mission not found")
    return m

@app.delete("/missions/{mission_id}", status_code=204)
def delete_mission(mission_id: int, session: Session = Depends(get_session)):
    try:
        ok = crud.delete_mission(session, mission_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not ok:
        raise HTTPException(status_code=404, detail="Mission not found")
    return

@app.post("/missions/{mission_id}/assign", response_model=schemas.MissionRead)
def assign_cat(mission_id: int, assign_in: schemas.MissionAssign, session: Session = Depends(get_session)):
    try:
        mission = crud.assign_cat_to_mission(session, mission_id, assign_in.cat_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return mission

# --- Targets operations ---
@app.patch("/targets/{target_id}/notes", response_model=schemas.TargetRead)
def update_target_notes(target_id: int, payload: dict, session: Session = Depends(get_session)):
    new_notes = payload.get("notes")
    if new_notes is None:
        raise HTTPException(status_code=400, detail="Missing 'notes' in body")
    try:
        t = crud.update_target_notes(session, target_id, new_notes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return t

@app.post("/targets/{target_id}/complete", response_model=schemas.TargetRead)
def complete_target(target_id: int, session: Session = Depends(get_session)):
    try:
        t = crud.mark_target_completed(session, target_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return t

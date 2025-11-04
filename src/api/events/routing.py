import os
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from sqlalchemy import func, case, Float, cast

from timescaledb.hyperfunctions import time_bucket
from api.db.session import get_session
from .models import ( 
    EventModel, 
    EventBucketSchema, 
    EventCreateSchema,
    EventUpdateSchema,
    get_utc_now
)
from api.db.config import DATABASE_URL
from typing import List

router = APIRouter()

DEFAULT_LOOKUP_PAGES =  [
        "/", "/about", "/pricing", "/contact", 
        "/blog", "/products", "/login", "/signup",
        "/dashboard", "/settings"
    ]

# Get Data
@router.get("/", response_model=List[EventBucketSchema])
def read_events(
        duration: str = Query(default="1 day"),
        pages : List = Query(default=None),
        session:Session = Depends(get_session)
    ):

    os_case = case(
    (EventModel.user_agent.ilike('%windows%'),'Windows'),
    (EventModel.user_agent.ilike('%machintosh%'),'MachOS'),
    (EventModel.user_agent.ilike('%iphone%'),'iOS'),
    (EventModel.user_agent.ilike('%android%'),'Android'),
    (EventModel.user_agent.ilike('%linux%'),'Linux'),
    else_= 'Other'
    ).label("operation_system")

    bucket = time_bucket(duration, EventModel.time)
    lookup_pages = pages if isinstance(pages, list) and len(pages) > 0 else DEFAULT_LOOKUP_PAGES
   
    query = (
        select(
            bucket.label("bucket"),
            os_case,            
            EventModel.page.label("page"),
            func.avg(cast(EventModel.duration, Float)).label('avg_duration'),
            func.count().label("count"),
        ).where(
            EventModel.page.in_(lookup_pages)
        )        
        .group_by(
            bucket,
            os_case,
            EventModel.page,
        ).order_by(
            bucket,
            os_case,
            EventModel.page
        )
        
    )
    result = session.exec(query).fetchall()

    print(os.environ.get("DATABASE_URL"),DATABASE_URL)
    return result


# post Data /api/events
@router.post("/", response_model=EventModel)
def create_event(payload:EventCreateSchema, session:Session = Depends(get_session)):
    
    data = payload.model_dump() 
    obj = EventModel.model_validate(data)
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj


# Get Single data
@router.get("/{event_id}", response_model=EventModel)
def get_event(event_id:int, session:Session = Depends(get_session)):

    query = select(EventModel).where(EventModel.id == event_id)
    result = session.exec(query).first()
    if not result:
        raise HTTPException(status_code=404, detail="Event not found")

    return result

# Update Single data
# @router.put("/{event_id}", response_model=EventModel)
# def update_events(event_id:int, payload:EventUpdateSchema, session:Session = Depends(get_session)):

    query = select(EventModel).where(EventModel.id == event_id)
    obj = session.exec(query).first()
    
    if not obj:
        raise HTTPException(status_code=404, detail="Event not found")
    
    data = payload.model_dump() 

    for k, v in data.items():
        setattr(obj, k, v)

    obj.updated_at = get_utc_now()
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj

# Delete Single data
@router.delete("/{event_id}", response_model=EventModel)
def delete_event(event_id:int, session:Session = Depends(get_session)):

    obj = session.get(EventModel, event_id)
   

    if not obj:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Delete the object from session
    session.delete(obj)
    session.commit()

    return obj
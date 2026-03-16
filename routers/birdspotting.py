from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from database import get_session
from models.birdspotting import BirdspottingCreate, BirdspottingRead
from repositories.birdspotting import BirdspottingRepository

router = APIRouter(prefix="/birdspotting", tags=["Birdspotting"])


def get_birdspotting_repository(
	session: Annotated[Session, Depends(get_session)],
) -> BirdspottingRepository:
	"""Provide a birdspotting repository bound to the current database session."""
	return BirdspottingRepository(session)


@router.get("/", response_model=List[BirdspottingRead])
async def get_birdspottings(
	repo: Annotated[BirdspottingRepository, Depends(get_birdspotting_repository)],
):
	"""Return all birdspotting observations."""
	return repo.get_all()


@router.get("/{item_id}", response_model=BirdspottingRead)
async def get_birdspotting(
	item_id: int,
	repo: Annotated[BirdspottingRepository, Depends(get_birdspotting_repository)],
):
	"""Return one birdspotting observation by id."""
	item = repo.get_one(item_id)
	if item is None:
		raise HTTPException(status_code=404, detail="Birdspotting not found")
	return item


@router.post("/", response_model=BirdspottingRead, status_code=201)
async def add_birdspotting(
	payload: BirdspottingCreate,
	repo: Annotated[BirdspottingRepository, Depends(get_birdspotting_repository)],
):
	"""Create a birdspotting observation linked to an existing bird."""
	try:
		return repo.insert(payload)
	except ValueError as exc:
		raise HTTPException(status_code=404, detail=str(exc)) from exc

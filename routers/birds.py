from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from database import get_session
from models.birds import Bird, BirdCreate
from repositories.birds import BirdRepository

router = APIRouter(prefix="/birds", tags=["Birds"])


def get_birds_repository(
	session: Annotated[Session, Depends(get_session)],
) -> BirdRepository:
	"""Provide a bird repository bound to the current database session."""
	return BirdRepository(session)


@router.get("/", response_model=List[Bird])
async def get_birds(repo: Annotated[BirdRepository, Depends(get_birds_repository)]):
	"""Return all birds."""
	return repo.get_all()


@router.post("/", response_model=Bird, status_code=201)
async def add_bird(
	bird: BirdCreate,
	repo: Annotated[BirdRepository, Depends(get_birds_repository)],
):
	"""Create a bird linked to an existing species."""
	try:
		return repo.insert(bird)
	except ValueError as exc:
		if str(exc) == "Species not found":
			raise HTTPException(status_code=404, detail=str(exc)) from exc
		raise HTTPException(status_code=409, detail=str(exc)) from exc

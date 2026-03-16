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
	return BirdRepository(session)


@router.get("/", response_model=List[Bird])
async def get_birds(repo: Annotated[BirdRepository, Depends(get_birds_repository)]):
	return repo.get_all()


@router.post("/", response_model=Bird)
async def add_bird(
	bird: BirdCreate,
	repo: Annotated[BirdRepository, Depends(get_birds_repository)],
):
	try:
		return repo.insert(bird)
	except ValueError as exc:
		raise HTTPException(status_code=404, detail=str(exc)) from exc

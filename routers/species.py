from typing import List, Annotated
from fastapi import APIRouter, Depends
from sqlmodel import Session
from database import get_session
from models.species import Species, SpeciesCreate
from repositories.species import SpeciesRepository

router = APIRouter(prefix="/species", tags=["Species"])


def get_species_repository(
    session: Annotated[Session, Depends(get_session)],
) -> SpeciesRepository:
    """Provide a species repository bound to the current database session."""
    return SpeciesRepository(session)


@router.get("/", response_model=List[Species])
async def get_species(repo: Annotated[SpeciesRepository, Depends(get_species_repository)]):
    """Return all species records."""
    return repo.get_all()


@router.post("/", response_model=Species, status_code=201)
async def add_species(species: SpeciesCreate, repo: Annotated[SpeciesRepository, Depends(get_species_repository)]):
    """Create a species record."""
    return repo.insert(species)
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select
from models.birds import Bird, BirdCreate
from models.species import Species


class BirdRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        statement = select(Bird)
        items = self.session.exec(statement).all()
        return items

    def insert(self, payload: BirdCreate):
        species = self.session.get(Species, payload.species_id)
        if species is None:
            raise ValueError("Species not found")

        item = Bird.model_validate(payload)
        self.session.add(item)
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise ValueError("Bird ring_code already exists") from exc
        self.session.refresh(item)
        return item
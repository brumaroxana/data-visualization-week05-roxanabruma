from sqlmodel import Session, select
from models.birds import Bird
from models.birdspotting import Birdspotting, BirdspottingCreate


class BirdspottingRepository:
	def __init__(self, session: Session):
		self.session = session

	def get_all(self):
		statement = select(Birdspotting)
		items = self.session.exec(statement).all()
		return items

	def get_one(self, item_id: int):
		item = self.session.get(Birdspotting, item_id)
		return item

	def insert(self, payload: BirdspottingCreate):
		bird = self.session.get(Bird, payload.bird_id)
		if bird is None:
			raise ValueError("Bird not found")

		item = Birdspotting.model_validate(payload)
		self.session.add(item)
		self.session.commit()
		self.session.refresh(item)
		return item

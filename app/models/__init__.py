# SCRUM-101: Import all ORM models so SQLAlchemy's metadata is populated
# before Base.metadata.create_all() is called.
from app.models.owner import Owner          # noqa: F401
from app.models.vet import Vet              # noqa: F401
from app.models.dog import Dog              # noqa: F401
from app.models.vaccination import Vaccination  # noqa: F401
from app.models.dog_vaccination import DogVaccination  # noqa: F401

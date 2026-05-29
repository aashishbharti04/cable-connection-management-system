"""SQLAlchemy ORM models.

Importing this package registers every model on ``Base.metadata`` so that
``init_db()`` can create the corresponding tables.
"""

from app.models.customer import Customer
from app.models.maintenance import MaintenanceRecord
from app.models.suggestion import Suggestion
from app.models.user import User

__all__ = ["User", "Customer", "MaintenanceRecord", "Suggestion"]

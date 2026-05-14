# DeclarativeBase is the base class used by SQLAlchemy models
from sqlalchemy.orm import DeclarativeBase


# All database models will inherit from this class
class Base(DeclarativeBase):
    pass

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for SQLAlchemy ORM models.

    Business modules will declare their own models by inheriting from this class.
    Keep this module free of application-specific table definitions.
    """

from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Pets(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String)
    owner_token = Column(String)
    name = Column(String)
    type = Column(String)
    personality = Column(String)
    base_color = Column(String)
    stage = Column(String)
    mood = Column(String)
    hunger = Column(Integer)
    happiness = Column(Integer)
    energy = Column(Integer)
    cleanliness = Column(Integer)
    care_points = Column(Integer)
    coins = Column(Integer)
    is_sleeping = Column(Integer)
    equipped_accessory = Column(String, nullable=True)
    equipped_wallpaper = Column(String, nullable=True)
    equipped_rug = Column(String, nullable=True)
    equipped_toy = Column(String, nullable=True)
    inventory = Column(String)
    reaction_counts = Column(String)
    last_updated_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Reactions(Base):
    __tablename__ = "reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pet_id = Column(Integer)
    reaction_type = Column(String)
    visitor_key = Column(String, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))



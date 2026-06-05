from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Pets(BaseModel):
    slug: str
    owner_token: str
    name: str
    type: str
    personality: str
    base_color: str
    stage: str
    mood: str
    hunger: int
    happiness: int
    energy: int
    cleanliness: int
    care_points: int
    coins: int
    is_sleeping: int
    equipped_accessory: Optional[str]=None
    equipped_wallpaper: Optional[str]=None
    equipped_rug: Optional[str]=None
    equipped_toy: Optional[str]=None
    inventory: str
    reaction_counts: str
    last_updated_at_dt: Any
    created_at_dt: Any
    updated_at_dt: Any


class ReadPets(BaseModel):
    slug: str
    owner_token: str
    name: str
    type: str
    personality: str
    base_color: str
    stage: str
    mood: str
    hunger: int
    happiness: int
    energy: int
    cleanliness: int
    care_points: int
    coins: int
    is_sleeping: int
    equipped_accessory: Optional[str]=None
    equipped_wallpaper: Optional[str]=None
    equipped_rug: Optional[str]=None
    equipped_toy: Optional[str]=None
    inventory: str
    reaction_counts: str
    last_updated_at_dt: Any
    created_at_dt: Any
    updated_at_dt: Any
    class Config:
        from_attributes = True


class Reactions(BaseModel):
    pet_id: int
    reaction_type: str
    visitor_key: Optional[str]=None
    created_at_dt: Any


class ReadReactions(BaseModel):
    pet_id: int
    reaction_type: str
    visitor_key: Optional[str]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPets(BaseModel):
    slug: str = Field(..., max_length=100)
    owner_token: str = Field(..., max_length=255)
    name: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    personality: str = Field(..., max_length=50)
    base_color: str = Field(..., max_length=20)
    stage: str = Field(..., max_length=20)
    mood: str = Field(..., max_length=20)
    hunger: int = Field(...)
    happiness: int = Field(...)
    energy: int = Field(...)
    cleanliness: int = Field(...)
    care_points: int = Field(...)
    coins: int = Field(...)
    is_sleeping: int = Field(...)
    equipped_accessory: Optional[str]=None
    equipped_wallpaper: Optional[str]=None
    equipped_rug: Optional[str]=None
    equipped_toy: Optional[str]=None
    inventory: str = Field(..., max_length=100)
    reaction_counts: str = Field(..., max_length=100)
    last_updated_at_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutPetsId(BaseModel):
    id: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    owner_token: str = Field(..., max_length=255)
    name: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    personality: str = Field(..., max_length=50)
    base_color: str = Field(..., max_length=20)
    stage: str = Field(..., max_length=20)
    mood: str = Field(..., max_length=20)
    hunger: Union[int, float] = Field(...)
    happiness: Union[int, float] = Field(...)
    energy: Union[int, float] = Field(...)
    cleanliness: Union[int, float] = Field(...)
    care_points: Union[int, float] = Field(...)
    coins: Union[int, float] = Field(...)
    is_sleeping: Union[int, float] = Field(...)
    equipped_accessory: Optional[str]=None
    equipped_wallpaper: Optional[str]=None
    equipped_rug: Optional[str]=None
    equipped_toy: Optional[str]=None
    inventory: str = Field(..., max_length=100)
    reaction_counts: str = Field(..., max_length=100)
    last_updated_at_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReactions(BaseModel):
    pet_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=50)
    visitor_key: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    pet_id: Union[int, float] = Field(...)
    reaction_type: str = Field(..., max_length=50)
    visitor_key: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPetsIdQueryParams(BaseModel):
    """Query parameter validation for get_pets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

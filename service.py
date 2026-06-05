from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """mOiwQVnyMA2VPC74VolqhfqsVtyu-4deF8IaYaS7148="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Reactions)

    reactions_all = query.all()
    reactions_all = (
        [new_data.to_dict() for new_data in reactions_all]
        if reactions_all
        else reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_all": reactions_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def post_pets(
    request: Request,
    db: Session,
    raw_data: schemas.PostPets,
):
    slug: str = raw_data.slug
    owner_token: str = raw_data.owner_token
    name: str = raw_data.name
    type: str = raw_data.type
    personality: str = raw_data.personality
    base_color: str = raw_data.base_color
    stage: str = raw_data.stage
    mood: str = raw_data.mood
    hunger: Union[int, float] = raw_data.hunger
    happiness: Union[int, float] = raw_data.happiness
    energy: Union[int, float] = raw_data.energy
    cleanliness: Union[int, float] = raw_data.cleanliness
    care_points: Union[int, float] = raw_data.care_points
    coins: Union[int, float] = raw_data.coins
    is_sleeping: Union[int, float] = raw_data.is_sleeping
    equipped_accessory: str = raw_data.equipped_accessory
    equipped_wallpaper: str = raw_data.equipped_wallpaper
    equipped_rug: str = raw_data.equipped_rug
    equipped_toy: str = raw_data.equipped_toy
    inventory: str = raw_data.inventory
    reaction_counts: str = raw_data.reaction_counts
    last_updated_at_dt: str = convert_to_datetime(raw_data.last_updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "mood": mood,
        "name": name,
        "slug": slug,
        "type": type,
        "coins": coins,
        "stage": stage,
        "energy": energy,
        "hunger": hunger,
        "happiness": happiness,
        "inventory": inventory,
        "base_color": base_color,
        "care_points": care_points,
        "cleanliness": cleanliness,
        "is_sleeping": is_sleeping,
        "owner_token": owner_token,
        "personality": personality,
        "equipped_rug": equipped_rug,
        "equipped_toy": equipped_toy,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "reaction_counts": reaction_counts,
        "equipped_accessory": equipped_accessory,
        "equipped_wallpaper": equipped_wallpaper,
        "last_updated_at_dt": last_updated_at_dt,
    }
    new_pets = models.Pets(**record_to_be_added)
    db.add(new_pets)
    db.commit()
    db.refresh(new_pets)
    pets_inserted_record = new_pets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pets_inserted_record": pets_inserted_record},
    }
    return res


async def put_pets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPetsId,
):
    id: str = raw_data.id
    slug: str = raw_data.slug
    owner_token: str = raw_data.owner_token
    name: str = raw_data.name
    type: str = raw_data.type
    personality: str = raw_data.personality
    base_color: str = raw_data.base_color
    stage: str = raw_data.stage
    mood: str = raw_data.mood
    hunger: Union[int, float] = raw_data.hunger
    happiness: Union[int, float] = raw_data.happiness
    energy: Union[int, float] = raw_data.energy
    cleanliness: Union[int, float] = raw_data.cleanliness
    care_points: Union[int, float] = raw_data.care_points
    coins: Union[int, float] = raw_data.coins
    is_sleeping: Union[int, float] = raw_data.is_sleeping
    equipped_accessory: str = raw_data.equipped_accessory
    equipped_wallpaper: str = raw_data.equipped_wallpaper
    equipped_rug: str = raw_data.equipped_rug
    equipped_toy: str = raw_data.equipped_toy
    inventory: str = raw_data.inventory
    reaction_counts: str = raw_data.reaction_counts
    last_updated_at_dt: str = convert_to_datetime(raw_data.last_updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Pets)
    query = query.filter(and_(models.Pets.id == id))
    pets_edited_record = query.first()

    if pets_edited_record:
        for key, value in {
            "id": id,
            "mood": mood,
            "name": name,
            "slug": slug,
            "type": type,
            "coins": coins,
            "stage": stage,
            "energy": energy,
            "hunger": hunger,
            "happiness": happiness,
            "inventory": inventory,
            "base_color": base_color,
            "care_points": care_points,
            "cleanliness": cleanliness,
            "is_sleeping": is_sleeping,
            "owner_token": owner_token,
            "personality": personality,
            "equipped_rug": equipped_rug,
            "equipped_toy": equipped_toy,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "reaction_counts": reaction_counts,
            "equipped_accessory": equipped_accessory,
            "equipped_wallpaper": equipped_wallpaper,
            "last_updated_at_dt": last_updated_at_dt,
        }.items():
            setattr(pets_edited_record, key, value)

        db.commit()

        db.refresh(pets_edited_record)

        pets_edited_record = (
            pets_edited_record.to_dict()
            if hasattr(pets_edited_record, "to_dict")
            else vars(pets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pets_edited_record": pets_edited_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    reactions_one = query.first()

    reactions_one = (
        (
            reactions_one.to_dict()
            if hasattr(reactions_one, "to_dict")
            else vars(reactions_one)
        )
        if reactions_one
        else reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_one": reactions_one},
    }
    return res


async def post_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostReactions,
):
    pet_id: Union[int, float] = raw_data.pet_id
    reaction_type: str = raw_data.reaction_type
    visitor_key: str = raw_data.visitor_key
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "pet_id": pet_id,
        "visitor_key": visitor_key,
        "created_at_dt": created_at_dt,
        "reaction_type": reaction_type,
    }
    new_reactions = models.Reactions(**record_to_be_added)
    db.add(new_reactions)
    db.commit()
    db.refresh(new_reactions)
    reactions_inserted_record = new_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_inserted_record": reactions_inserted_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_pets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Pets)
    query = query.filter(and_(models.Pets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pets_deleted = record_to_delete.to_dict()
    else:
        pets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pets_deleted": pets_deleted},
    }
    return res


async def put_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReactionsId,
):
    id: str = raw_data.id
    pet_id: Union[int, float] = raw_data.pet_id
    reaction_type: str = raw_data.reaction_type
    visitor_key: str = raw_data.visitor_key
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))
    reactions_edited_record = query.first()

    if reactions_edited_record:
        for key, value in {
            "id": id,
            "pet_id": pet_id,
            "visitor_key": visitor_key,
            "created_at_dt": created_at_dt,
            "reaction_type": reaction_type,
        }.items():
            setattr(reactions_edited_record, key, value)

        db.commit()

        db.refresh(reactions_edited_record)

        reactions_edited_record = (
            reactions_edited_record.to_dict()
            if hasattr(reactions_edited_record, "to_dict")
            else vars(reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_edited_record": reactions_edited_record},
    }
    return res


async def delete_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reactions)
    query = query.filter(and_(models.Reactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reactions_deleted = record_to_delete.to_dict()
    else:
        reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reactions_deleted": reactions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """mOiwQVnyMA2VPC74VolqhfqsVtyu-4deF8IaYaS7148="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """mOiwQVnyMA2VPC74VolqhfqsVtyu-4deF8IaYaS7148=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaHNvdGkwM0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIxYjA3MmQ1ZjFkMGY0YWNhYWNmNmIxOWMxMGEyYWQwMSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBeXVzaFNvdGkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODEyNzYyMzcsICJleHBpcnlfdGltZSI6IDE3ODEyNzYyMzd9XYelcEvSHCtk0_F8fOxs6rvwY2XwcO2wpZBtkL5IALGHuYlhFk_ja4Aj_chqPa_H48S99EWJF_TC0-FMHqCQDw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b851ff5e6a8140a4b9e1a63d20f0af10",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_pets(
    request: Request,
    db: Session,
):

    query = db.query(models.Pets)

    pets_all = query.all()
    pets_all = [new_data.to_dict() for new_data in pets_all] if pets_all else pets_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pets_all": pets_all},
    }
    return res


async def get_pets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Pets)
    query = query.filter(and_(models.Pets.id == id))

    pets_one = query.first()

    pets_one = (
        (pets_one.to_dict() if hasattr(pets_one, "to_dict") else vars(pets_one))
        if pets_one
        else pets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pets_one": pets_one},
    }
    return res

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
    if isinstance(date_string, datetime):
        return date_string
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyc2NodWdoMjNAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMGZiM2FmYjNmYTQ5NDBiYWJiM2ZmMmYzYjEzMTNhMzMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiUnVwaW5kZXIgU2luZ2hDaHVnaCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzMzODE3MiwgImV4cGlyeV90aW1lIjogMTc4MzMzODE3Mn1KSN3JZMYkVXRn_LYCFFf_MQcTbfVQYjPh_TfOJ-RWruEsb4j_tod7Q7EF-rWMKXhCpMY7z6JMedreV8VWResP",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_07480df92e19484eb7bcce49581b89a7",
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


async def get_move_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.MoveProfiles)

    move_profiles_all = query.all()
    move_profiles_all = (
        [new_data.to_dict() for new_data in move_profiles_all]
        if move_profiles_all
        else move_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"move_profiles_all": move_profiles_all},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_boxes(
    request: Request,
    db: Session,
):

    query = db.query(models.Boxes)

    boxes_all = query.all()
    boxes_all = (
        [new_data.to_dict() for new_data in boxes_all] if boxes_all else boxes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boxes_all": boxes_all},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    move_profile_id: Union[int, float] = raw_data.move_profile_id
    title: str = raw_data.title
    phase: str = raw_data.phase
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    priority: str = raw_data.priority
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "phase": phase,
        "title": title,
        "priority": priority,
        "is_custom": is_custom,
        "due_date_dt": due_date_dt,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "move_profile_id": move_profile_id,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: str = raw_data.id
    move_profile_id: Union[int, float] = raw_data.move_profile_id
    title: str = raw_data.title
    phase: str = raw_data.phase
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    is_completed: Union[int, float] = raw_data.is_completed
    priority: str = raw_data.priority
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "phase": phase,
            "title": title,
            "priority": priority,
            "is_custom": is_custom,
            "due_date_dt": due_date_dt,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "move_profile_id": move_profile_id,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res


async def get_move_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MoveProfiles)
    query = query.filter(and_(models.MoveProfiles.id == id))

    move_profiles_one = query.first()

    move_profiles_one = (
        (
            move_profiles_one.to_dict()
            if hasattr(move_profiles_one, "to_dict")
            else vars(move_profiles_one)
        )
        if move_profiles_one
        else move_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"move_profiles_one": move_profiles_one},
    }
    return res


async def post_move_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostMoveProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    origin_address: str = raw_data.origin_address
    destination_address: str = raw_data.destination_address
    move_date_dt: str = convert_to_datetime(raw_data.move_date_dt)
    move_type: str = raw_data.move_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "move_type": move_type,
        "move_date_dt": move_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "origin_address": origin_address,
        "destination_address": destination_address,
    }
    new_move_profiles = models.MoveProfiles(**record_to_be_added)
    db.add(new_move_profiles)
    db.commit()
    db.refresh(new_move_profiles)
    move_profiles_inserted_record = new_move_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"move_profiles_inserted_record": move_profiles_inserted_record},
    }
    return res


async def put_move_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMoveProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    origin_address: str = raw_data.origin_address
    destination_address: str = raw_data.destination_address
    move_date_dt: str = convert_to_datetime(raw_data.move_date_dt)
    move_type: str = raw_data.move_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MoveProfiles)
    query = query.filter(and_(models.MoveProfiles.id == id))
    move_profiles_edited_record = query.first()

    if move_profiles_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "move_type": move_type,
            "move_date_dt": move_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "origin_address": origin_address,
            "destination_address": destination_address,
        }.items():
            setattr(move_profiles_edited_record, key, value)

        db.commit()

        db.refresh(move_profiles_edited_record)

        move_profiles_edited_record = (
            move_profiles_edited_record.to_dict()
            if hasattr(move_profiles_edited_record, "to_dict")
            else vars(move_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"move_profiles_edited_record": move_profiles_edited_record},
    }
    return res


async def delete_move_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MoveProfiles)
    query = query.filter(and_(models.MoveProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        move_profiles_deleted = record_to_delete.to_dict()
    else:
        move_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"move_profiles_deleted": move_profiles_deleted},
    }
    return res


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

    secret_key = """hAXrXxy2DxKjVNCWL8HD4oNtBu_sJYlDGOGXGMUC7CI="""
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


async def get_boxes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Boxes)
    query = query.filter(and_(models.Boxes.id == id))

    boxes_one = query.first()

    boxes_one = (
        (boxes_one.to_dict() if hasattr(boxes_one, "to_dict") else vars(boxes_one))
        if boxes_one
        else boxes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boxes_one": boxes_one},
    }
    return res


async def post_boxes(
    request: Request,
    db: Session,
    raw_data: schemas.PostBoxes,
):
    move_profile_id: Union[int, float] = raw_data.move_profile_id
    label: str = raw_data.label
    origin_room: str = raw_data.origin_room
    destination_room: str = raw_data.destination_room
    is_packed: Union[int, float] = raw_data.is_packed
    is_fragile: Union[int, float] = raw_data.is_fragile
    items_list: str = raw_data.items_list
    notes: str = raw_data.notes
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "label": label,
        "notes": notes,
        "is_packed": is_packed,
        "photo_url": photo_url,
        "is_fragile": is_fragile,
        "items_list": items_list,
        "origin_room": origin_room,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "move_profile_id": move_profile_id,
        "destination_room": destination_room,
    }
    new_boxes = models.Boxes(**record_to_be_added)
    db.add(new_boxes)
    db.commit()
    db.refresh(new_boxes)
    boxes_inserted_record = new_boxes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boxes_inserted_record": boxes_inserted_record},
    }
    return res


async def put_boxes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBoxesId,
):
    id: str = raw_data.id
    move_profile_id: Union[int, float] = raw_data.move_profile_id
    label: str = raw_data.label
    origin_room: str = raw_data.origin_room
    destination_room: str = raw_data.destination_room
    is_packed: Union[int, float] = raw_data.is_packed
    is_fragile: Union[int, float] = raw_data.is_fragile
    items_list: str = raw_data.items_list
    notes: str = raw_data.notes
    photo_url: str = raw_data.photo_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Boxes)
    query = query.filter(and_(models.Boxes.id == id))
    boxes_edited_record = query.first()

    if boxes_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "notes": notes,
            "is_packed": is_packed,
            "photo_url": photo_url,
            "is_fragile": is_fragile,
            "items_list": items_list,
            "origin_room": origin_room,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "move_profile_id": move_profile_id,
            "destination_room": destination_room,
        }.items():
            setattr(boxes_edited_record, key, value)

        db.commit()

        db.refresh(boxes_edited_record)

        boxes_edited_record = (
            boxes_edited_record.to_dict()
            if hasattr(boxes_edited_record, "to_dict")
            else vars(boxes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boxes_edited_record": boxes_edited_record},
    }
    return res


async def delete_boxes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Boxes)
    query = query.filter(and_(models.Boxes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        boxes_deleted = record_to_delete.to_dict()
    else:
        boxes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"boxes_deleted": boxes_deleted},
    }
    return res


async def get_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.Contacts)

    contacts_all = query.all()
    contacts_all = (
        [new_data.to_dict() for new_data in contacts_all]
        if contacts_all
        else contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_all": contacts_all},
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


async def get_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))

    contacts_one = query.first()

    contacts_one = (
        (
            contacts_one.to_dict()
            if hasattr(contacts_one, "to_dict")
            else vars(contacts_one)
        )
        if contacts_one
        else contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_one": contacts_one},
    }
    return res


async def post_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostContacts,
):
    move_profile_id: Union[int, float] = raw_data.move_profile_id
    name: str = raw_data.name
    provider_type: str = raw_data.provider_type
    phone: str = raw_data.phone
    email: str = raw_data.email
    notes: str = raw_data.notes
    booking_status: str = raw_data.booking_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "email": email,
        "notes": notes,
        "phone": phone,
        "created_at_dt": created_at_dt,
        "provider_type": provider_type,
        "updated_at_dt": updated_at_dt,
        "booking_status": booking_status,
        "move_profile_id": move_profile_id,
    }
    new_contacts = models.Contacts(**record_to_be_added)
    db.add(new_contacts)
    db.commit()
    db.refresh(new_contacts)
    contacts_inserted_record = new_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_inserted_record": contacts_inserted_record},
    }
    return res


async def put_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactsId,
):
    id: str = raw_data.id
    move_profile_id: Union[int, float] = raw_data.move_profile_id
    name: str = raw_data.name
    provider_type: str = raw_data.provider_type
    phone: str = raw_data.phone
    email: str = raw_data.email
    notes: str = raw_data.notes
    booking_status: str = raw_data.booking_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))
    contacts_edited_record = query.first()

    if contacts_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "email": email,
            "notes": notes,
            "phone": phone,
            "created_at_dt": created_at_dt,
            "provider_type": provider_type,
            "updated_at_dt": updated_at_dt,
            "booking_status": booking_status,
            "move_profile_id": move_profile_id,
        }.items():
            setattr(contacts_edited_record, key, value)

        db.commit()

        db.refresh(contacts_edited_record)

        contacts_edited_record = (
            contacts_edited_record.to_dict()
            if hasattr(contacts_edited_record, "to_dict")
            else vars(contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_edited_record": contacts_edited_record},
    }
    return res


async def delete_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Contacts)
    query = query.filter(and_(models.Contacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contacts_deleted = record_to_delete.to_dict()
    else:
        contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contacts_deleted": contacts_deleted},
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

    secret_key = """hAXrXxy2DxKjVNCWL8HD4oNtBu_sJYlDGOGXGMUC7CI="""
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
            """hAXrXxy2DxKjVNCWL8HD4oNtBu_sJYlDGOGXGMUC7CI=""",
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

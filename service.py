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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJLb2ZpcHJvbWlzZTdAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNGFmNTQyNzQ4NWYzNGY4NWJhOGQ0OTQ0NTgzZTI3MjciLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiNGFmNTQyNzQ4NWYzNGY4NWJhOGQ0OTQ0NTgzZTI3MjciLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODEyMzE4NDEsICJleHBpcnlfdGltZSI6IDE3ODEyMzE4NDF9DFBeXjJdgFSRn6EF9OaduN0gfkMAVGNDmGh5Xv_acXxkwz6iEsYpiXPfzPDUECm-mmunCPKd9_6jmLM7u4DLDg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_cab20eee3feb471998ed13a29fd28c84",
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


async def get_dealership_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.DealershipStats)

    dealership_stats_all = query.all()
    dealership_stats_all = (
        [new_data.to_dict() for new_data in dealership_stats_all]
        if dealership_stats_all
        else dealership_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dealership_stats_all": dealership_stats_all},
    }
    return res


async def get_dealership_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DealershipStats)
    query = query.filter(and_(models.DealershipStats.id == id))

    dealership_stats_one = query.first()

    dealership_stats_one = (
        (
            dealership_stats_one.to_dict()
            if hasattr(dealership_stats_one, "to_dict")
            else vars(dealership_stats_one)
        )
        if dealership_stats_one
        else dealership_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dealership_stats_one": dealership_stats_one},
    }
    return res


async def post_dealership_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostDealershipStats,
):
    stat_label: str = raw_data.stat_label
    stat_value: str = raw_data.stat_value
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "sort_order": sort_order,
        "stat_label": stat_label,
        "stat_value": stat_value,
        "created_at_dt": created_at_dt,
    }
    new_dealership_stats = models.DealershipStats(**record_to_be_added)
    db.add(new_dealership_stats)
    db.commit()
    db.refresh(new_dealership_stats)
    dealership_stats_inserted_record = new_dealership_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dealership_stats_inserted_record": dealership_stats_inserted_record},
    }
    return res


async def put_dealership_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDealershipStatsId,
):
    id: str = raw_data.id
    stat_label: str = raw_data.stat_label
    stat_value: str = raw_data.stat_value
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DealershipStats)
    query = query.filter(and_(models.DealershipStats.id == id))
    dealership_stats_edited_record = query.first()

    if dealership_stats_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "sort_order": sort_order,
            "stat_label": stat_label,
            "stat_value": stat_value,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(dealership_stats_edited_record, key, value)

        db.commit()

        db.refresh(dealership_stats_edited_record)

        dealership_stats_edited_record = (
            dealership_stats_edited_record.to_dict()
            if hasattr(dealership_stats_edited_record, "to_dict")
            else vars(dealership_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dealership_stats_edited_record": dealership_stats_edited_record},
    }
    return res


async def delete_dealership_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DealershipStats)
    query = query.filter(and_(models.DealershipStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dealership_stats_deleted = record_to_delete.to_dict()
    else:
        dealership_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dealership_stats_deleted": dealership_stats_deleted},
    }
    return res


async def get_team_members(
    request: Request,
    db: Session,
):

    query = db.query(models.TeamMembers)

    team_members_all = query.all()
    team_members_all = (
        [new_data.to_dict() for new_data in team_members_all]
        if team_members_all
        else team_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"team_members_all": team_members_all},
    }
    return res


async def get_team_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TeamMembers)
    query = query.filter(and_(models.TeamMembers.id == id))

    team_members_one = query.first()

    team_members_one = (
        (
            team_members_one.to_dict()
            if hasattr(team_members_one, "to_dict")
            else vars(team_members_one)
        )
        if team_members_one
        else team_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"team_members_one": team_members_one},
    }
    return res


async def post_team_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostTeamMembers,
):
    full_name: str = raw_data.full_name
    job_title: str = raw_data.job_title
    bio: str = raw_data.bio
    photo_url: str = raw_data.photo_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bio": bio,
        "full_name": full_name,
        "is_active": is_active,
        "job_title": job_title,
        "photo_url": photo_url,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_team_members = models.TeamMembers(**record_to_be_added)
    db.add(new_team_members)
    db.commit()
    db.refresh(new_team_members)
    team_members_inserted_record = new_team_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"team_members_inserted_record": team_members_inserted_record},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductImages)

    product_images_all = query.all()
    product_images_all = (
        [new_data.to_dict() for new_data in product_images_all]
        if product_images_all
        else product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_all": product_images_all},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    name: str = raw_data.name
    category: str = raw_data.category
    description: str = raw_data.description
    price: float = raw_data.price
    stock_status: str = raw_data.stock_status
    featured: Union[int, float] = raw_data.featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "price": price,
        "category": category,
        "featured": featured,
        "description": description,
        "stock_status": stock_status,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    description: str = raw_data.description
    price: float = raw_data.price
    stock_status: str = raw_data.stock_status
    featured: Union[int, float] = raw_data.featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "price": price,
            "category": category,
            "featured": featured,
            "description": description,
            "stock_status": stock_status,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def get_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    product_images_one = query.first()

    product_images_one = (
        (
            product_images_one.to_dict()
            if hasattr(product_images_one, "to_dict")
            else vars(product_images_one)
        )
        if product_images_one
        else product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_one": product_images_one},
    }
    return res


async def post_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "is_primary": is_primary,
        "product_id": product_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_product_images = models.ProductImages(**record_to_be_added)
    db.add(new_product_images)
    db.commit()
    db.refresh(new_product_images)
    product_images_inserted_record = new_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_inserted_record": product_images_inserted_record},
    }
    return res


async def put_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))
    product_images_edited_record = query.first()

    if product_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "is_primary": is_primary,
            "product_id": product_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_images_edited_record, key, value)

        db.commit()

        db.refresh(product_images_edited_record)

        product_images_edited_record = (
            product_images_edited_record.to_dict()
            if hasattr(product_images_edited_record, "to_dict")
            else vars(product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_edited_record": product_images_edited_record},
    }
    return res


async def delete_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_images_deleted = record_to_delete.to_dict()
    else:
        product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_deleted": product_images_deleted},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def put_team_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTeamMembersId,
):
    id: str = raw_data.id
    full_name: str = raw_data.full_name
    job_title: str = raw_data.job_title
    bio: str = raw_data.bio
    photo_url: str = raw_data.photo_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TeamMembers)
    query = query.filter(and_(models.TeamMembers.id == id))
    team_members_edited_record = query.first()

    if team_members_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "full_name": full_name,
            "is_active": is_active,
            "job_title": job_title,
            "photo_url": photo_url,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(team_members_edited_record, key, value)

        db.commit()

        db.refresh(team_members_edited_record)

        team_members_edited_record = (
            team_members_edited_record.to_dict()
            if hasattr(team_members_edited_record, "to_dict")
            else vars(team_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"team_members_edited_record": team_members_edited_record},
    }
    return res


async def delete_team_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TeamMembers)
    query = query.filter(and_(models.TeamMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        team_members_deleted = record_to_delete.to_dict()
    else:
        team_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"team_members_deleted": team_members_deleted},
    }
    return res


async def get_vehicle_images(
    request: Request,
    db: Session,
):

    query = db.query(models.VehicleImages)

    vehicle_images_all = query.all()
    vehicle_images_all = (
        [new_data.to_dict() for new_data in vehicle_images_all]
        if vehicle_images_all
        else vehicle_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_images_all": vehicle_images_all},
    }
    return res


async def get_vehicle_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VehicleImages)
    query = query.filter(and_(models.VehicleImages.id == id))

    vehicle_images_one = query.first()

    vehicle_images_one = (
        (
            vehicle_images_one.to_dict()
            if hasattr(vehicle_images_one, "to_dict")
            else vars(vehicle_images_one)
        )
        if vehicle_images_one
        else vehicle_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_images_one": vehicle_images_one},
    }
    return res


async def post_vehicle_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicleImages,
):
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "image_url": image_url,
        "is_primary": is_primary,
        "sort_order": sort_order,
        "vehicle_id": vehicle_id,
        "created_at_dt": created_at_dt,
    }
    new_vehicle_images = models.VehicleImages(**record_to_be_added)
    db.add(new_vehicle_images)
    db.commit()
    db.refresh(new_vehicle_images)
    vehicle_images_inserted_record = new_vehicle_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_images_inserted_record": vehicle_images_inserted_record},
    }
    return res


async def put_vehicle_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehicleImagesId,
):
    id: str = raw_data.id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    image_url: str = raw_data.image_url
    sort_order: Union[int, float] = raw_data.sort_order
    is_primary: Union[int, float] = raw_data.is_primary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.VehicleImages)
    query = query.filter(and_(models.VehicleImages.id == id))
    vehicle_images_edited_record = query.first()

    if vehicle_images_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "is_primary": is_primary,
            "sort_order": sort_order,
            "vehicle_id": vehicle_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(vehicle_images_edited_record, key, value)

        db.commit()

        db.refresh(vehicle_images_edited_record)

        vehicle_images_edited_record = (
            vehicle_images_edited_record.to_dict()
            if hasattr(vehicle_images_edited_record, "to_dict")
            else vars(vehicle_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_images_edited_record": vehicle_images_edited_record},
    }
    return res


async def delete_vehicle_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VehicleImages)
    query = query.filter(and_(models.VehicleImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicle_images_deleted = record_to_delete.to_dict()
    else:
        vehicle_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_images_deleted": vehicle_images_deleted},
    }
    return res


async def get_vehicles(
    request: Request,
    db: Session,
):

    query = db.query(models.Vehicles)

    vehicles_all = query.all()
    vehicles_all = (
        [new_data.to_dict() for new_data in vehicles_all]
        if vehicles_all
        else vehicles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_all": vehicles_all},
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


async def get_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    vehicles_one = query.first()

    vehicles_one = (
        (
            vehicles_one.to_dict()
            if hasattr(vehicles_one, "to_dict")
            else vars(vehicles_one)
        )
        if vehicles_one
        else vehicles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_one": vehicles_one},
    }
    return res


async def post_vehicles(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicles,
):
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    price: float = raw_data.price
    mileage: Union[int, float] = raw_data.mileage
    fuel_type: str = raw_data.fuel_type
    transmission: str = raw_data.transmission
    color: str = raw_data.color
    vin: str = raw_data.vin
    condition: str = raw_data.condition
    description: str = raw_data.description
    status: str = raw_data.status
    featured: Union[int, float] = raw_data.featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "vin": vin,
        "make": make,
        "year": year,
        "color": color,
        "model": model,
        "price": price,
        "status": status,
        "mileage": mileage,
        "featured": featured,
        "condition": condition,
        "fuel_type": fuel_type,
        "description": description,
        "transmission": transmission,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_vehicles = models.Vehicles(**record_to_be_added)
    db.add(new_vehicles)
    db.commit()
    db.refresh(new_vehicles)
    vehicles_inserted_record = new_vehicles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_inserted_record": vehicles_inserted_record},
    }
    return res


async def put_vehicles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehiclesId,
):
    id: str = raw_data.id
    make: str = raw_data.make
    model: str = raw_data.model
    year: Union[int, float] = raw_data.year
    price: float = raw_data.price
    mileage: Union[int, float] = raw_data.mileage
    fuel_type: str = raw_data.fuel_type
    transmission: str = raw_data.transmission
    color: str = raw_data.color
    vin: str = raw_data.vin
    condition: str = raw_data.condition
    description: str = raw_data.description
    status: str = raw_data.status
    featured: Union[int, float] = raw_data.featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))
    vehicles_edited_record = query.first()

    if vehicles_edited_record:
        for key, value in {
            "id": id,
            "vin": vin,
            "make": make,
            "year": year,
            "color": color,
            "model": model,
            "price": price,
            "status": status,
            "mileage": mileage,
            "featured": featured,
            "condition": condition,
            "fuel_type": fuel_type,
            "description": description,
            "transmission": transmission,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(vehicles_edited_record, key, value)

        db.commit()

        db.refresh(vehicles_edited_record)

        vehicles_edited_record = (
            vehicles_edited_record.to_dict()
            if hasattr(vehicles_edited_record, "to_dict")
            else vars(vehicles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_edited_record": vehicles_edited_record},
    }
    return res


async def delete_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicles_deleted = record_to_delete.to_dict()
    else:
        vehicles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_deleted": vehicles_deleted},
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


async def get_inquiries(
    request: Request,
    db: Session,
):

    query = db.query(models.Inquiries)

    inquiries_all = query.all()
    inquiries_all = (
        [new_data.to_dict() for new_data in inquiries_all]
        if inquiries_all
        else inquiries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inquiries_all": inquiries_all},
    }
    return res


async def get_inquiries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Inquiries)
    query = query.filter(and_(models.Inquiries.id == id))

    inquiries_one = query.first()

    inquiries_one = (
        (
            inquiries_one.to_dict()
            if hasattr(inquiries_one, "to_dict")
            else vars(inquiries_one)
        )
        if inquiries_one
        else inquiries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inquiries_one": inquiries_one},
    }
    return res


async def post_inquiries(
    request: Request,
    db: Session,
    raw_data: schemas.PostInquiries,
):
    inquiry_type: str = raw_data.inquiry_type
    reference_id: Union[int, float] = raw_data.reference_id
    customer_name: str = raw_data.customer_name
    customer_email: str = raw_data.customer_email
    customer_phone: str = raw_data.customer_phone
    message: str = raw_data.message
    preferred_date: str = convert_to_datetime(raw_data.preferred_date)
    status: str = raw_data.status
    admin_notes: str = raw_data.admin_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "message": message,
        "admin_notes": admin_notes,
        "inquiry_type": inquiry_type,
        "reference_id": reference_id,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "updated_at_dt": updated_at_dt,
        "customer_email": customer_email,
        "customer_phone": customer_phone,
        "preferred_date": preferred_date,
    }
    new_inquiries = models.Inquiries(**record_to_be_added)
    db.add(new_inquiries)
    db.commit()
    db.refresh(new_inquiries)
    inquiries_inserted_record = new_inquiries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inquiries_inserted_record": inquiries_inserted_record},
    }
    return res


async def put_inquiries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInquiriesId,
):
    id: str = raw_data.id
    inquiry_type: str = raw_data.inquiry_type
    reference_id: Union[int, float] = raw_data.reference_id
    customer_name: str = raw_data.customer_name
    customer_email: str = raw_data.customer_email
    customer_phone: str = raw_data.customer_phone
    message: str = raw_data.message
    preferred_date: str = convert_to_datetime(raw_data.preferred_date)
    status: str = raw_data.status
    admin_notes: str = raw_data.admin_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Inquiries)
    query = query.filter(and_(models.Inquiries.id == id))
    inquiries_edited_record = query.first()

    if inquiries_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "message": message,
            "admin_notes": admin_notes,
            "inquiry_type": inquiry_type,
            "reference_id": reference_id,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "updated_at_dt": updated_at_dt,
            "customer_email": customer_email,
            "customer_phone": customer_phone,
            "preferred_date": preferred_date,
        }.items():
            setattr(inquiries_edited_record, key, value)

        db.commit()

        db.refresh(inquiries_edited_record)

        inquiries_edited_record = (
            inquiries_edited_record.to_dict()
            if hasattr(inquiries_edited_record, "to_dict")
            else vars(inquiries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inquiries_edited_record": inquiries_edited_record},
    }
    return res


async def delete_inquiries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Inquiries)
    query = query.filter(and_(models.Inquiries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inquiries_deleted = record_to_delete.to_dict()
    else:
        inquiries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inquiries_deleted": inquiries_deleted},
    }
    return res


async def get_testimonials(
    request: Request,
    db: Session,
):

    query = db.query(models.Testimonials)

    testimonials_all = query.all()
    testimonials_all = (
        [new_data.to_dict() for new_data in testimonials_all]
        if testimonials_all
        else testimonials_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_all": testimonials_all},
    }
    return res


async def get_site_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.SiteSettings)

    site_settings_all = query.all()
    site_settings_all = (
        [new_data.to_dict() for new_data in site_settings_all]
        if site_settings_all
        else site_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"site_settings_all": site_settings_all},
    }
    return res


async def get_testimonials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Testimonials)
    query = query.filter(and_(models.Testimonials.id == id))

    testimonials_one = query.first()

    testimonials_one = (
        (
            testimonials_one.to_dict()
            if hasattr(testimonials_one, "to_dict")
            else vars(testimonials_one)
        )
        if testimonials_one
        else testimonials_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_one": testimonials_one},
    }
    return res


async def post_testimonials(
    request: Request,
    db: Session,
    raw_data: schemas.PostTestimonials,
):
    customer_name: str = raw_data.customer_name
    customer_title: str = raw_data.customer_title
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    vehicle_reference: str = raw_data.vehicle_reference
    is_featured: Union[int, float] = raw_data.is_featured
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "is_active": is_active,
        "is_featured": is_featured,
        "review_text": review_text,
        "created_at_dt": created_at_dt,
        "customer_name": customer_name,
        "customer_title": customer_title,
        "vehicle_reference": vehicle_reference,
    }
    new_testimonials = models.Testimonials(**record_to_be_added)
    db.add(new_testimonials)
    db.commit()
    db.refresh(new_testimonials)
    testimonials_inserted_record = new_testimonials.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_inserted_record": testimonials_inserted_record},
    }
    return res


async def put_testimonials_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTestimonialsId,
):
    id: str = raw_data.id
    customer_name: str = raw_data.customer_name
    customer_title: str = raw_data.customer_title
    rating: Union[int, float] = raw_data.rating
    review_text: str = raw_data.review_text
    vehicle_reference: str = raw_data.vehicle_reference
    is_featured: Union[int, float] = raw_data.is_featured
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Testimonials)
    query = query.filter(and_(models.Testimonials.id == id))
    testimonials_edited_record = query.first()

    if testimonials_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "is_active": is_active,
            "is_featured": is_featured,
            "review_text": review_text,
            "created_at_dt": created_at_dt,
            "customer_name": customer_name,
            "customer_title": customer_title,
            "vehicle_reference": vehicle_reference,
        }.items():
            setattr(testimonials_edited_record, key, value)

        db.commit()

        db.refresh(testimonials_edited_record)

        testimonials_edited_record = (
            testimonials_edited_record.to_dict()
            if hasattr(testimonials_edited_record, "to_dict")
            else vars(testimonials_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_edited_record": testimonials_edited_record},
    }
    return res


async def delete_testimonials_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Testimonials)
    query = query.filter(and_(models.Testimonials.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        testimonials_deleted = record_to_delete.to_dict()
    else:
        testimonials_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"testimonials_deleted": testimonials_deleted},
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

    secret_key = """DcxrdYmLze64AXSJuQt6zoy_O8vVP7CuBzA0Q1esY50="""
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


async def get_site_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SiteSettings)
    query = query.filter(and_(models.SiteSettings.id == id))

    site_settings_one = query.first()

    site_settings_one = (
        (
            site_settings_one.to_dict()
            if hasattr(site_settings_one, "to_dict")
            else vars(site_settings_one)
        )
        if site_settings_one
        else site_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"site_settings_one": site_settings_one},
    }
    return res


async def post_site_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostSiteSettings,
):
    setting_key: str = raw_data.setting_key
    setting_value: str = raw_data.setting_value
    setting_group: str = raw_data.setting_group
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "setting_key": setting_key,
        "setting_group": setting_group,
        "setting_value": setting_value,
        "updated_at_dt": updated_at_dt,
    }
    new_site_settings = models.SiteSettings(**record_to_be_added)
    db.add(new_site_settings)
    db.commit()
    db.refresh(new_site_settings)
    site_settings_inserted_record = new_site_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"site_settings_inserted_record": site_settings_inserted_record},
    }
    return res


async def put_site_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSiteSettingsId,
):
    id: str = raw_data.id
    setting_key: str = raw_data.setting_key
    setting_value: str = raw_data.setting_value
    setting_group: str = raw_data.setting_group
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SiteSettings)
    query = query.filter(and_(models.SiteSettings.id == id))
    site_settings_edited_record = query.first()

    if site_settings_edited_record:
        for key, value in {
            "id": id,
            "setting_key": setting_key,
            "setting_group": setting_group,
            "setting_value": setting_value,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(site_settings_edited_record, key, value)

        db.commit()

        db.refresh(site_settings_edited_record)

        site_settings_edited_record = (
            site_settings_edited_record.to_dict()
            if hasattr(site_settings_edited_record, "to_dict")
            else vars(site_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"site_settings_edited_record": site_settings_edited_record},
    }
    return res


async def delete_site_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SiteSettings)
    query = query.filter(and_(models.SiteSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        site_settings_deleted = record_to_delete.to_dict()
    else:
        site_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"site_settings_deleted": site_settings_deleted},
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

    secret_key = """DcxrdYmLze64AXSJuQt6zoy_O8vVP7CuBzA0Q1esY50="""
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


async def get_services(
    request: Request,
    db: Session,
):

    query = db.query(models.Services)

    services_all = query.all()
    services_all = (
        [new_data.to_dict() for new_data in services_all]
        if services_all
        else services_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_all": services_all},
    }
    return res


async def get_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))

    services_one = query.first()

    services_one = (
        (
            services_one.to_dict()
            if hasattr(services_one, "to_dict")
            else vars(services_one)
        )
        if services_one
        else services_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_one": services_one},
    }
    return res


async def post_services(
    request: Request,
    db: Session,
    raw_data: schemas.PostServices,
):
    name: str = raw_data.name
    category: str = raw_data.category
    description: str = raw_data.description
    price_range: str = raw_data.price_range
    duration_estimate: str = raw_data.duration_estimate
    icon_url: str = raw_data.icon_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "category": category,
        "icon_url": icon_url,
        "is_active": is_active,
        "description": description,
        "price_range": price_range,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "duration_estimate": duration_estimate,
    }
    new_services = models.Services(**record_to_be_added)
    db.add(new_services)
    db.commit()
    db.refresh(new_services)
    services_inserted_record = new_services.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_inserted_record": services_inserted_record},
    }
    return res


async def put_services_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServicesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    description: str = raw_data.description
    price_range: str = raw_data.price_range
    duration_estimate: str = raw_data.duration_estimate
    icon_url: str = raw_data.icon_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))
    services_edited_record = query.first()

    if services_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "category": category,
            "icon_url": icon_url,
            "is_active": is_active,
            "description": description,
            "price_range": price_range,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "duration_estimate": duration_estimate,
        }.items():
            setattr(services_edited_record, key, value)

        db.commit()

        db.refresh(services_edited_record)

        services_edited_record = (
            services_edited_record.to_dict()
            if hasattr(services_edited_record, "to_dict")
            else vars(services_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_edited_record": services_edited_record},
    }
    return res


async def delete_services_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Services)
    query = query.filter(and_(models.Services.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        services_deleted = record_to_delete.to_dict()
    else:
        services_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"services_deleted": services_deleted},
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
            """DcxrdYmLze64AXSJuQt6zoy_O8vVP7CuBzA0Q1esY50=""",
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

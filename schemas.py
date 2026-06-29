from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Boxes(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    label: str
    origin_room: Optional[str]=None
    destination_room: Optional[str]=None
    is_packed: Optional[Union[int, float]]=None
    is_fragile: Optional[Union[int, float]]=None
    items_list: Optional[str]=None
    notes: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBoxes(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    label: str
    origin_room: Optional[str]=None
    destination_room: Optional[str]=None
    is_packed: Optional[Union[int, float]]=None
    is_fragile: Optional[Union[int, float]]=None
    items_list: Optional[str]=None
    notes: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Contacts(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    name: str
    provider_type: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    notes: Optional[str]=None
    booking_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadContacts(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    name: str
    provider_type: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    notes: Optional[str]=None
    booking_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MoveProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    origin_address: Optional[str]=None
    destination_address: Optional[str]=None
    move_date_dt: Optional[Any]=None
    move_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMoveProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    origin_address: Optional[str]=None
    destination_address: Optional[str]=None
    move_date_dt: Optional[Any]=None
    move_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    title: str
    phase: Optional[str]=None
    due_date_dt: Optional[Any]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    title: str
    phase: Optional[str]=None
    due_date_dt: Optional[Any]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostTasks(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=200)
    phase: Optional[str]=None
    due_date_dt: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    move_profile_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=200)
    phase: Optional[str]=None
    due_date_dt: Optional[str]=None
    is_completed: Optional[Union[int, float]]=None
    priority: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMoveProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=100)
    origin_address: Optional[str]=None
    destination_address: Optional[str]=None
    move_date_dt: Optional[str]=None
    move_type: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMoveProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=100)
    origin_address: Optional[str]=None
    destination_address: Optional[str]=None
    move_date_dt: Optional[str]=None
    move_type: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBoxes(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    label: str = Field(..., max_length=100)
    origin_room: Optional[str]=None
    destination_room: Optional[str]=None
    is_packed: Optional[Union[int, float]]=None
    is_fragile: Optional[Union[int, float]]=None
    items_list: Optional[str]=None
    notes: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBoxesId(BaseModel):
    id: str = Field(..., max_length=100)
    move_profile_id: Optional[Union[int, float]]=None
    label: str = Field(..., max_length=100)
    origin_room: Optional[str]=None
    destination_room: Optional[str]=None
    is_packed: Optional[Union[int, float]]=None
    is_fragile: Optional[Union[int, float]]=None
    items_list: Optional[str]=None
    notes: Optional[str]=None
    photo_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContacts(BaseModel):
    move_profile_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    provider_type: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    notes: Optional[str]=None
    booking_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    move_profile_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    provider_type: Optional[str]=None
    phone: Optional[str]=None
    email: Optional[str]=None
    notes: Optional[str]=None
    booking_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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

class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMoveProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_move_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMoveProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_move_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBoxesIdQueryParams(BaseModel):
    """Query parameter validation for get_boxes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBoxesIdQueryParams(BaseModel):
    """Query parameter validation for delete_boxes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

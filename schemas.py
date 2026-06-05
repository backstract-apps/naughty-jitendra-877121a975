from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DealershipStats(BaseModel):
    stat_label: str
    stat_value: str
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDealershipStats(BaseModel):
    stat_label: str
    stat_value: str
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Inquiries(BaseModel):
    inquiry_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    customer_name: str
    customer_email: str
    customer_phone: Optional[str]=None
    message: Optional[str]=None
    preferred_date: Optional[str]=None
    status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInquiries(BaseModel):
    inquiry_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    customer_name: str
    customer_email: str
    customer_phone: Optional[str]=None
    message: Optional[str]=None
    preferred_date: Optional[str]=None
    status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductImages(BaseModel):
    product_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProductImages(BaseModel):
    product_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    name: str
    category: str
    description: Optional[str]=None
    price: float
    stock_status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    name: str
    category: str
    description: Optional[str]=None
    price: float
    stock_status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Services(BaseModel):
    name: str
    category: Optional[str]=None
    description: Optional[str]=None
    price_range: Optional[str]=None
    duration_estimate: Optional[str]=None
    icon_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadServices(BaseModel):
    name: str
    category: Optional[str]=None
    description: Optional[str]=None
    price_range: Optional[str]=None
    duration_estimate: Optional[str]=None
    icon_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SiteSettings(BaseModel):
    setting_key: str
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadSiteSettings(BaseModel):
    setting_key: str
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TeamMembers(BaseModel):
    full_name: str
    job_title: str
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadTeamMembers(BaseModel):
    full_name: str
    job_title: str
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Testimonials(BaseModel):
    customer_name: str
    customer_title: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    review_text: str
    vehicle_reference: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadTestimonials(BaseModel):
    customer_name: str
    customer_title: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    review_text: str
    vehicle_reference: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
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


class VehicleImages(BaseModel):
    vehicle_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadVehicleImages(BaseModel):
    vehicle_id: int
    image_url: str
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Vehicles(BaseModel):
    make: str
    model: str
    year: int
    price: float
    mileage: Optional[Union[int, float]]=None
    fuel_type: Optional[str]=None
    transmission: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    condition: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVehicles(BaseModel):
    make: str
    model: str
    year: int
    price: float
    mileage: Optional[Union[int, float]]=None
    fuel_type: Optional[str]=None
    transmission: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    condition: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostDealershipStats(BaseModel):
    stat_label: str = Field(..., max_length=150)
    stat_value: str = Field(..., max_length=100)
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDealershipStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    stat_label: str = Field(..., max_length=150)
    stat_value: str = Field(..., max_length=100)
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTeamMembers(BaseModel):
    full_name: str = Field(..., max_length=150)
    job_title: str = Field(..., max_length=100)
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    name: str = Field(..., max_length=255)
    category: str = Field(..., max_length=100)
    description: Optional[str]=None
    price: Any = Field(...)
    stock_status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    category: str = Field(..., max_length=100)
    description: Optional[str]=None
    price: Any = Field(...)
    stock_status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductImages(BaseModel):
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTeamMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    full_name: str = Field(..., max_length=150)
    job_title: str = Field(..., max_length=100)
    bio: Optional[str]=None
    photo_url: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVehicleImages(BaseModel):
    vehicle_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehicleImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    vehicle_id: Union[int, float] = Field(...)
    image_url: str = Field(..., max_length=500)
    sort_order: Optional[Union[int, float]]=None
    is_primary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVehicles(BaseModel):
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    year: Union[int, float] = Field(...)
    price: Any = Field(...)
    mileage: Optional[Union[int, float]]=None
    fuel_type: Optional[str]=None
    transmission: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    condition: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehiclesId(BaseModel):
    id: str = Field(..., max_length=100)
    make: str = Field(..., max_length=100)
    model: str = Field(..., max_length=100)
    year: Union[int, float] = Field(...)
    price: Any = Field(...)
    mileage: Optional[Union[int, float]]=None
    fuel_type: Optional[str]=None
    transmission: Optional[str]=None
    color: Optional[str]=None
    vin: Optional[str]=None
    condition: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    featured: Optional[Union[int, float]]=None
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



class PostInquiries(BaseModel):
    inquiry_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=150)
    customer_email: str = Field(..., max_length=255)
    customer_phone: Optional[str]=None
    message: Optional[str]=None
    preferred_date: Optional[str]=None
    status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInquiriesId(BaseModel):
    id: str = Field(..., max_length=100)
    inquiry_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    customer_name: str = Field(..., max_length=150)
    customer_email: str = Field(..., max_length=255)
    customer_phone: Optional[str]=None
    message: Optional[str]=None
    preferred_date: Optional[str]=None
    status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTestimonials(BaseModel):
    customer_name: str = Field(..., max_length=150)
    customer_title: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    review_text: str = Field(..., max_length=100)
    vehicle_reference: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTestimonialsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_name: str = Field(..., max_length=150)
    customer_title: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    review_text: str = Field(..., max_length=100)
    vehicle_reference: Optional[str]=None
    is_featured: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSiteSettings(BaseModel):
    setting_key: str = Field(..., max_length=100)
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSiteSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    setting_key: str = Field(..., max_length=100)
    setting_value: Optional[str]=None
    setting_group: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostServices(BaseModel):
    name: str = Field(..., max_length=255)
    category: Optional[str]=None
    description: Optional[str]=None
    price_range: Optional[str]=None
    duration_estimate: Optional[str]=None
    icon_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServicesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    category: Optional[str]=None
    description: Optional[str]=None
    price_range: Optional[str]=None
    duration_estimate: Optional[str]=None
    icon_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDealershipStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_dealership_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDealershipStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_dealership_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTeamMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_team_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTeamMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_team_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVehicleImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicle_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVehicleImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicle_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInquiriesIdQueryParams(BaseModel):
    """Query parameter validation for get_inquiries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInquiriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_inquiries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTestimonialsIdQueryParams(BaseModel):
    """Query parameter validation for get_testimonials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTestimonialsIdQueryParams(BaseModel):
    """Query parameter validation for delete_testimonials_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSiteSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_site_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSiteSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_site_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServicesIdQueryParams(BaseModel):
    """Query parameter validation for get_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_services_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True

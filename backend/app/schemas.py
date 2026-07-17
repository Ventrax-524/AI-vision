from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class Resp(BaseModel):
    code: int = 200
    msg: str = "success"
    data: dict | list | None = {}

class UserBase(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    role_type: int = 3

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nickname: Optional[str]
    avatar: Optional[str]
    credit_score: int
    role_type: int
    is_certified: int
    balance: Decimal
    frozen_balance: Decimal

class UserProfile(UserOut):
    phone_masked: Optional[str] = None
    real_name_masked: Optional[str] = None

class LoginReq(BaseModel):
    phone: str
    code: str

class CertifyReq(BaseModel):
    real_name: str
    id_card: str

class TaskBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=128)
    description: Optional[str] = None
    category: str = Field(..., pattern="^(砍价|陪同|谈判|排队|其他)$")
    address: Optional[str] = None
    lat_lng: Optional[str] = None
    meet_time: datetime
    estimated_duration: int = Field(default=60, ge=10)
    reward: Decimal = Field(..., gt=0)
    penalty: Decimal = Field(..., ge=20)

class TaskCreate(TaskBase):
    pass

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    seller_id: int
    title: str
    description: Optional[str]
    category: str
    address: Optional[str]
    lat_lng: Optional[str]
    meet_time: datetime
    estimated_duration: int
    reward: Decimal
    penalty: Decimal
    status: int
    created_at: datetime
    seller_nickname: Optional[str] = None
    seller_credit_score: Optional[int] = None
    distance_text: Optional[str] = None

class TaskDetail(TaskOut):
    pass

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_id: int
    buyer_id: int
    status: int
    accept_time: datetime
    complete_time: Optional[datetime]
    confirm_time: Optional[datetime]
    created_at: datetime
    task: Optional[TaskOut] = None

class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    amount: Decimal
    type: int
    balance_after: Decimal
    description: Optional[str]
    created_at: datetime

class DisputeCreate(BaseModel):
    order_id: int
    reason: str = Field(..., min_length=5)
    proof_images: Optional[List[str]] = []

class DisputeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_id: int
    initiator_id: int
    reason: str
    status: int
    result: Optional[str]
    created_at: datetime
    resolved_at: Optional[datetime]

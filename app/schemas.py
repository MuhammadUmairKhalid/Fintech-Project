from pydantic import BaseModel, EmailStr
from datetime import datetime
from decimal import Decimal
from enum import Enum

class UserCreate(BaseModel):
    username: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TransactionType(str, Enum):
    credit = "credit"
    debit = "debit"

class TransactionCreate(BaseModel):
    amount: Decimal
    type: TransactionType
    description: str

class TransactionOut(BaseModel):
    id: int
    amount: Decimal
    type: TransactionType
    description: str
    timestamp: datetime

    class Config:
        orm_mode = True

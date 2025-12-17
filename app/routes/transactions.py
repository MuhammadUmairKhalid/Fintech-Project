from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from app.database import SessionLocal
from app import models, schemas
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
import os

router = APIRouter(prefix="/transactions", tags=["Transactions"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    email = payload.get("sub")
    return db.query(models.User).filter_by(email=email).first()

@router.post("/")
def create_transaction(
    tx: schemas.TransactionCreate,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if tx.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    new_tx = models.Transaction(
        **tx.dict(),
        user_id=user.id
    )
    db.add(new_tx)
    db.commit()
    return {"message": "Transaction created"}

@router.get("/", response_model=list[schemas.TransactionOut])
def list_transactions(
    start_date: date | None = None,
    end_date: date | None = None,
    tx_type: schemas.TransactionType | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, le=100),
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    q = db.query(models.Transaction).filter_by(user_id=user.id)

    if start_date:
        q = q.filter(models.Transaction.timestamp >= start_date)
    if end_date:
        q = q.filter(models.Transaction.timestamp <= end_date)
    if tx_type:
        q = q.filter(models.Transaction.type == tx_type)
    if min_amount:
        q = q.filter(models.Transaction.amount >= min_amount)
    if max_amount:
        q = q.filter(models.Transaction.amount <= max_amount)

    return q.offset((page - 1) * size).limit(size).all()

@router.get("/summary")
def transaction_summary(user=Depends(get_current_user), db: Session = Depends(get_db)):
    credits = db.query(func.sum(models.Transaction.amount)).filter_by(
        user_id=user.id, type="credit"
    ).scalar() or 0

    debits = db.query(func.sum(models.Transaction.amount)).filter_by(
        user_id=user.id, type="debit"
    ).scalar() or 0

    return {
        "total_credits": credits,
        "total_debits": debits,
        "current_balance": credits - debits
    }

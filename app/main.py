from fastapi import FastAPI
from app.database import Base, engine
from app.routes import users, transactions
import logging

logging.basicConfig(level=logging.INFO)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FinTech Transaction API")

app.include_router(users.router)
app.include_router(transactions.router)

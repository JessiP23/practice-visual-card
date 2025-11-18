from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import random
import uuid
from sqlalchemy.ext.declarative import declarative_base

app = FastAPI()
Base = declarative_base()

# Database setup
engine = create_engine('sqlite:///cards.db')
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)

# Request models
class CreateCardRequest(BaseModel):
    account_id: int
    spending_limit: float

class TransactionRequest(BaseModel):
    card_id: int
    amount: float
    merchant_name: str

# CRITICAL: Idempotency cache (in production: use Redis)
idempotency_cache = {}

@app.post("/cards")
def create_card(request: CreateCardRequest):
    db = SessionLocal()
    try:
        # Check account exists
        account = db.query(Account).filter(Account.id == request.account_id).first()
        if not account:
            raise HTTPException(404, "Account not found")
        
        # Generate card number (simplified)
        card_number = str(random.randint(1000000000000000, 9999999999999999))
        
        card = VirtualCard(
            account_id=request.account_id,
            card_number=card_number,
            spending_limit=request.spending_limit
        )
        db.add(card)
        db.commit()
        db.refresh(card)
        return {"card_id": card.id, "card_number": card.card_number, "status": card.status.value}
    finally:
        db.close()

@app.post("/transactions")
def process_transaction(
    request: TransactionRequest,
    idempotency_key: str = Header(None)
):
    """
    CRITICAL: Demonstrates idempotency handling
    """
    if not idempotency_key:
        raise HTTPException(400, "Idempotency-Key header required")
    
    # Check if already processed
    if idempotency_key in idempotency_cache:
        return idempotency_cache[idempotency_key]
    
    db = SessionLocal()
    try:
        # Check if key exists in DB (persistent check)
        existing = db.query(Transaction).filter(
            Transaction.idempotency_key == idempotency_key
        ).first()
        if existing:
            return {"transaction_id": existing.id, "status": "duplicate_prevented"}
        
        # Get card
        card = db.query(VirtualCard).filter(VirtualCard.id == request.card_id).first()
        if not card:
            raise HTTPException(404, "Card not found")
        
        # Check card status
        if card.status != CardStatus.ACTIVE:
            raise HTTPException(400, f"Card is {card.status.value}")
        
        # Check spending limit
        new_spent = card.spent_amount + request.amount
        if new_spent > card.spending_limit:
            raise HTTPException(400, "Spending limit exceeded")
        
        # Process transaction (ATOMIC)
        transaction = Transaction(
            card_id=request.card_id,
            amount=request.amount,
            merchant_name=request.merchant_name,
            idempotency_key=idempotency_key
        )
        card.spent_amount = new_spent
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        result = {
            "transaction_id": transaction.id,
            "status": "success",
            "remaining_limit": float(card.spending_limit - card.spent_amount)
        }
        
        # Cache result
        idempotency_cache[idempotency_key] = result
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(500, f"Transaction failed: {str(e)}")
    finally:
        db.close()

@app.get("/cards/{card_id}")
def get_card(card_id: int):
    db = SessionLocal()
    try:
        card = db.query(VirtualCard).filter(VirtualCard.id == card_id).first()
        if not card:
            raise HTTPException(404, "Card not found")
        
        return {
            "card_id": card.id,
            "spending_limit": float(card.spending_limit),
            "spent_amount": float(card.spent_amount),
            "remaining": float(card.spending_limit - card.spent_amount),
            "status": card.status.value
        }
    finally:
        db.close()

@app.patch("/cards/{card_id}/freeze")
def freeze_card(card_id: int):
    db = SessionLocal()
    try:
        card = db.query(VirtualCard).filter(VirtualCard.id == card_id).first()
        if not card:
            raise HTTPException(404, "Card not found")
        
        card.status = CardStatus.FROZEN
        db.commit()
        return {"status": "frozen"}
    finally:
        db.close()
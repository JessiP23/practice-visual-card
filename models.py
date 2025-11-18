from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class CardStatus(enum.Enum):
    ACTIVE = "active"
    FROZEN = "frozen"
    CANCELLED = "cancelled"

class Account(Base):
    __tablename__ = "accounts"
    
    id = Column(Integer, primary_key=True)
    owner_name = Column(String(100), nullable=False)
    balance = Column(Numeric(10, 2), default=0.00)  # DECIMAL for money!
    created_at = Column(DateTime, default=datetime.utcnow)

class VirtualCard(Base):
    __tablename__ = "cards"
    
    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey('accounts.id'), nullable=False)
    card_number = Column(String(16), unique=True)  # Simulated
    spending_limit = Column(Numeric(10, 2), nullable=False)
    spent_amount = Column(Numeric(10, 2), default=0.00)
    status = Column(Enum(CardStatus), default=CardStatus.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True)
    card_id = Column(Integer, ForeignKey('cards.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    merchant_name = Column(String(100))
    timestamp = Column(DateTime, default=datetime.utcnow)
    idempotency_key = Column(String(100), unique=True, index=True)
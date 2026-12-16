from sqlalchemy import (
    Column, BigInteger, String, Text, Date, Numeric,
    DateTime, ForeignKey, Index, UniqueConstraint, text
)
from sqlalchemy.sql import func
from app.db import Base


class User(Base):
    __tablename__ = "users" #python class name "user"

    id = Column(BigInteger, primary_key=True, autoincrement=True) #automatically add 1,2,3... to related Postgres BIGSERIAL
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now()) #dateTime, save the timezone-aware timestamp, avoid the different time at different country


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True)  # random 32-byte hex token
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False) #related to users.id, if user being delete, all session/category/expense/budget also being delete as well
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)


class Category(Base):
    __tablename__ = "categories"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    color = Column(String, nullable=False, default="#888888")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_category_user_name"),
    )


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(BigInteger, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True) #ondelete = set null, if category being delete, keep the expense, just change the caegory_id become null, in case user's money disappear
    amount = Column(Numeric(12, 2), nullable=False) #numeric = money using exact decimal, not using float(max 12 numbers, 2 number for sens behind)
    description = Column(Text)
    spent_on = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now()) # server_default, let Postgres fill in the timenow, not Python

    __table_args__ = (
        Index("idx_expenses_user_date", "user_id", text("spent_on DESC")), # boost the query of clicking user + date
    )


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(BigInteger, ForeignKey("categories.id", ondelete="CASCADE"), nullable=True)
    month = Column(Date, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        Index(
            "uq_budget_overall",
            "user_id", "month",
            unique=True,
            postgresql_where=text("category_id IS NULL"), # partial unique index, fix the Postgres stated the NULL as distinct(this is a bug, but being fixed by this code)
        ),
        Index(
            "uq_budget_category",
            "user_id", "category_id", "month",
            unique=True,
            postgresql_where=text("category_id IS NOT NULL"),
        ),
    )
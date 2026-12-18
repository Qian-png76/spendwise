from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator


# ==================== AUTH ====================

class RegisterIn(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=72)

    @field_validator("email")
    @classmethod
    def email_must_have_at(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("Invalid email format")
        return v


class LoginIn(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    # from_attributes=True 允许直接从 SQLAlchemy 对象读取属性
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


# ==================== CATEGORIES ====================

class CategoryIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    color: str = Field(default="#888888", max_length=7)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    color: str | None = Field(default=None, max_length=7)


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    color: str
    created_at: datetime


# ==================== EXPENSES ====================

class ExpenseIn(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category_id: int | None = None
    description: str | None = Field(default=None, max_length=500)
    spent_on: date


class ExpenseUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    category_id: int | None = None
    description: str | None = Field(default=None, max_length=500)
    spent_on: date | None = None


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int | None
    amount: Decimal
    description: str | None
    spent_on: date
    created_at: datetime


class ExpensePage(BaseModel):
    total: int
    page: int
    per_page: int
    items: list[ExpenseOut]


# ==================== BUDGETS ====================

class BudgetIn(BaseModel):
    category_id: int | None = None  # None = overall budget
    month: date
    amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    @field_validator("month")
    @classmethod
    def must_be_first_day_of_month(cls, v: date) -> date:
        if v.day != 1:
            raise ValueError("month must be the first day of the month (e.g. 2026-12-01)")
        return v


class BudgetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int | None
    month: date
    amount: Decimal


# ==================== DASHBOARD ====================

class CategorySpend(BaseModel):
    category_id: int | None
    category_name: str
    color: str
    total: Decimal


class MonthSummary(BaseModel):
    month: str
    total_spent: Decimal
    by_category: list[CategorySpend]
    overall_budget: Decimal | None
    remaining: Decimal | None


class TrendPoint(BaseModel):
    month: str
    total: Decimal


class ProjectionOut(BaseModel):
    month: str
    projection: Decimal | None
    mae: Decimal | None
    months_used: int
    reason: str | None = None
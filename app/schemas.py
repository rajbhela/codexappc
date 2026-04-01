from datetime import date, datetime
from decimal import Decimal
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    expense_date: date
    category: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)
    amount: Decimal = Field(gt=0)


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    expense_date: date
    category: str
    description: str
    amount: Decimal
    formatted_amount: str
    created_at: datetime


class DailyTotal(BaseModel):
    date: date
    total: str


class ReportPeriod(BaseModel):
    start_date: date
    end_date: date


class ExpenseReport(BaseModel):
    period: ReportPeriod
    total_expense: str
    daily_totals: List[DailyTotal]
    expenses: List[ExpenseOut]

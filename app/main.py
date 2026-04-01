from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import APP_NAME
from app.database import Base, engine, get_db
from app.models import Expense
from app.schemas import DailyTotal, ExpenseCreate, ExpenseOut, ExpenseReport, ReportPeriod

app = FastAPI(title=APP_NAME)


@app.get("/")
def homepage() -> FileResponse:
    return FileResponse("app/static/index.html")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


def format_currency(value: Decimal) -> str:
    return f"${value:,.2f}"


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "app": APP_NAME}


@app.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db)) -> ExpenseOut:
    expense = Expense(
        expense_date=payload.expense_date,
        category=payload.category.strip(),
        description=payload.description.strip(),
        amount=payload.amount,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)

    return ExpenseOut(
        id=expense.id,
        expense_date=expense.expense_date,
        category=expense.category,
        description=expense.description,
        amount=expense.amount,
        formatted_amount=format_currency(expense.amount),
        created_at=expense.created_at,
    )


@app.get("/expenses", response_model=ExpenseReport)
def get_expenses_report(
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
) -> ExpenseReport:
    today = date.today()
    report_start = start_date or today.replace(day=1)
    report_end = end_date or today

    if report_start > report_end:
        raise HTTPException(status_code=400, detail="start_date must be <= end_date")

    expenses: List[Expense] = (
        db.query(Expense)
        .filter(Expense.expense_date >= report_start, Expense.expense_date <= report_end)
        .order_by(Expense.expense_date.desc(), Expense.id.desc())
        .all()
    )

    daily_rows = (
        db.query(Expense.expense_date, func.sum(Expense.amount).label("day_total"))
        .filter(Expense.expense_date >= report_start, Expense.expense_date <= report_end)
        .group_by(Expense.expense_date)
        .order_by(Expense.expense_date.asc())
        .all()
    )

    total_raw = sum((Decimal(str(item.amount)) for item in expenses), Decimal("0"))

    expenses_out = [
        ExpenseOut(
            id=item.id,
            expense_date=item.expense_date,
            category=item.category,
            description=item.description,
            amount=item.amount,
            formatted_amount=format_currency(item.amount),
            created_at=item.created_at,
        )
        for item in expenses
    ]

    daily_totals = [
        DailyTotal(date=row.expense_date, total=format_currency(row.day_total))
        for row in daily_rows
    ]

    return ExpenseReport(
        period=ReportPeriod(start_date=report_start, end_date=report_end),
        total_expense=format_currency(total_raw),
        daily_totals=daily_totals,
        expenses=expenses_out,
    )


@app.get("/expenses/all", response_model=List[ExpenseOut])
def get_all_expenses(db: Session = Depends(get_db)) -> List[ExpenseOut]:
    expenses: List[Expense] = (
        db.query(Expense)
        .order_by(Expense.expense_date.desc(), Expense.id.desc())
        .all()
    )

    return [
        ExpenseOut(
            id=item.id,
            expense_date=item.expense_date,
            category=item.category,
            description=item.description,
            amount=item.amount,
            formatted_amount=format_currency(item.amount),
            created_at=item.created_at,
        )
        for item in expenses
    ]

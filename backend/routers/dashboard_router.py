from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import UsersModel
from backend.dependencies.auth import get_current_user

from backend.schemas.dashboard_schema import DashboardKPIsResponse, DashboardCashflowPoint
from backend.services.dashboard_service import get_dashboard_kpis, get_dashboard_cashflow


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/kpis", response_model=DashboardKPIsResponse)
def read_dashboard_kpis(
    mes: int = Query(..., ge=1, le=12),
    ano: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return get_dashboard_kpis(db, current_user.id, mes, ano)


@router.get("/cashflow", response_model=list[DashboardCashflowPoint])
def read_dashboard_cashflow(
    mes: int = Query(..., ge=1, le=12),
    ano: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db),
    current_user: UsersModel = Depends(get_current_user),
):
    return get_dashboard_cashflow(db, current_user.id, mes, ano)
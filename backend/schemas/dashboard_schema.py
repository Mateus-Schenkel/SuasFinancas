from datetime import date
from pydantic import BaseModel


class DashboardKPIsResponse(BaseModel):
    saldo_atual: float
    receitas_mes: float
    despesas_mes: float
    economia_mes: float
    pct_economia: float
    maior_despesa: float


class DashboardCashflowPoint(BaseModel):
    data: date
    saldo: float
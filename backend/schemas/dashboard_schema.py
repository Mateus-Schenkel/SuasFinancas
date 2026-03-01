from pydantic import BaseModel
from datetime import date

class DashboardKPIsResponse(BaseModel):
    saldo_atual: float
    saldo_fim_periodo: float
    data_fim_periodo: date

    receitas_mes: float
    despesas_mes: float
    economia_mes: float
    pct_economia: float
    maior_despesa: float

class DashboardCashflowPoint(BaseModel):
    data: date
    saldo: float
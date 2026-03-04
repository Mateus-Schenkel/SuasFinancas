from datetime import date
from pydantic import BaseModel

class DashboardKPIsResponse(BaseModel):
    saldo_ate_hoje: float
    data_ate_hoje: date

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
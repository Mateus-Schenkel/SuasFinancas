from datetime import date, datetime, timedelta
from calendar import monthrange
from zoneinfo import ZoneInfo

from sqlalchemy import func, case
from sqlalchemy.orm import Session

from backend.models import TransactionsModel


def _month_bounds(ano: int, mes: int):
    dt_ini = date(ano, mes, 1)
    dt_fim = date(ano, mes, monthrange(ano, mes)[1])
    if mes == 12:
        dt_next = date(ano + 1, 1, 1)
    else:
        dt_next = date(ano, mes + 1, 1)
    return dt_ini, dt_fim, dt_next


def get_dashboard_kpis(db: Session, user_id: int, mes: int, ano: int) -> dict:
    dt_ini, dt_fim, dt_next = _month_bounds(ano, mes)

    # KPIs do mês (intervalo: [dt_ini, dt_next) )
    result = (
        db.query(
            func.coalesce(
                func.sum(
                    case(
                        (TransactionsModel.type == "income", func.abs(TransactionsModel.amount)),
                        else_=0
                    )
                ),
                0
            ).label("receitas_mes"),
            func.coalesce(
                func.sum(
                    case(
                        (TransactionsModel.type == "expense", func.abs(TransactionsModel.amount)),
                        else_=0
                    )
                ),
                0
            ).label("despesas_mes"),
            func.coalesce(
                func.max(
                    case(
                        (TransactionsModel.type == "expense", func.abs(TransactionsModel.amount)),
                        else_=None
                    )
                ),
                0
            ).label("maior_despesa"),
        )
        .filter(TransactionsModel.user_id == user_id)
        .filter(TransactionsModel.transaction_date >= dt_ini)
        .filter(TransactionsModel.transaction_date < dt_next)
        .one()
    )

    receitas_mes = float(result.receitas_mes or 0)
    despesas_mes = float(result.despesas_mes or 0)
    maior_despesa = float(result.maior_despesa or 0)

    economia_mes = receitas_mes - despesas_mes
    pct_economia = (economia_mes / receitas_mes * 100) if receitas_mes > 0 else 0.0

    # -----------------------------
    # SALDO ATÉ HOJE (novo conceito de "saldo atual")
    # -----------------------------
    today_sp = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    tomorrow_sp = today_sp + timedelta(days=1)

    tx_ate_hoje = (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        # "até hoje" => transaction_date < amanhã (inclui transações datadas de hoje)
        .filter(TransactionsModel.transaction_date < tomorrow_sp)
        .order_by(TransactionsModel.transaction_date.desc(), TransactionsModel.id.desc())
        .first()
    )
    saldo_ate_hoje = float(tx_ate_hoje.running_balance) if (tx_ate_hoje and tx_ate_hoje.running_balance is not None) else 0.0

    # -----------------------------
    # SALDO NO FIM DO PERÍODO SELECIONADO (fim do mês)
    # -----------------------------
    tx_fim = (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        .filter(TransactionsModel.transaction_date < dt_next)
        .order_by(TransactionsModel.transaction_date.desc(), TransactionsModel.id.desc())
        .first()
    )
    saldo_fim_periodo = float(tx_fim.running_balance) if (tx_fim and tx_fim.running_balance is not None) else 0.0

    return {
        # novo: saldo "atual" até hoje
        "saldo_ate_hoje": saldo_ate_hoje,
        "data_ate_hoje": today_sp,

        # continua existindo: fim do mês selecionado
        "saldo_fim_periodo": saldo_fim_periodo,
        "data_fim_periodo": dt_fim,

        # KPIs do mês selecionado
        "receitas_mes": receitas_mes,
        "despesas_mes": despesas_mes,
        "economia_mes": economia_mes,
        "pct_economia": pct_economia,
        "maior_despesa": maior_despesa,
    }


def get_dashboard_cashflow(db: Session, user_id: int, mes: int, ano: int) -> list[dict]:
    dt_ini, dt_fim, dt_next = _month_bounds(ano, mes)

    rows = (
        db.query(
            TransactionsModel.transaction_date,
            TransactionsModel.running_balance,
            TransactionsModel.id,
        )
        .filter(TransactionsModel.user_id == user_id)
        .filter(TransactionsModel.transaction_date >= dt_ini)
        .filter(TransactionsModel.transaction_date < dt_next)
        .order_by(TransactionsModel.transaction_date.asc(), TransactionsModel.id.asc())
        .all()
    )

    last_by_day: dict[date, float] = {}
    for tx_date, running_balance, _tx_id in rows:
        if tx_date is None or running_balance is None:
            continue
        d = tx_date.date() if isinstance(tx_date, datetime) else tx_date
        last_by_day[d] = float(running_balance)

    points = [{"data": d, "saldo": last_by_day[d]} for d in sorted(last_by_day)]

    # Se o mês não teve transações, opcionalmente devolve 1 ponto no fim do mês
    if not points:
        tx_fim = (
            db.query(TransactionsModel)
            .filter(TransactionsModel.user_id == user_id)
            .filter(TransactionsModel.transaction_date < dt_next)
            .order_by(TransactionsModel.transaction_date.desc(), TransactionsModel.id.desc())
            .first()
        )
        if tx_fim and tx_fim.running_balance is not None:
            return [{"data": dt_fim, "saldo": float(tx_fim.running_balance)}]

    return points
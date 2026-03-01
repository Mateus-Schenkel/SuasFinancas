from datetime import date, datetime
from calendar import monthrange

from sqlalchemy import func, case
from sqlalchemy.orm import Session

from backend.models import TransactionsModel

def _month_date_range(ano: int, mes: int):
    start = date(ano, mes, 1)
    last_day = monthrange(ano, mes)[1]
    end = date(ano, mes, last_day)
    return start, end


def get_dashboard_kpis(db: Session, user_id: int, mes: int, ano: int) -> dict:
    dt_ini, dt_fim = _month_date_range(ano, mes)

    # 1) Receitas / despesas / maior despesa do mês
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
        .filter(TransactionsModel.transaction_date <= dt_fim)
        .one()
    )

    receitas_mes = float(result.receitas_mes or 0)
    despesas_mes = float(result.despesas_mes or 0)
    maior_despesa = float(result.maior_despesa or 0)

    economia_mes = receitas_mes - despesas_mes
    pct_economia = (economia_mes / receitas_mes * 100) if receitas_mes > 0 else 0.0

    # 2) Saldo atual (opção A: último running_balance consolidado)
    last_tx = (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        .order_by(
            TransactionsModel.transaction_date.desc(),
            TransactionsModel.id.desc()
        )
        .first()
    )

    saldo_atual = float(last_tx.running_balance) if (last_tx and last_tx.running_balance is not None) else 0.0

    # saldo no fim do período selecionado (NOVO)
    tx_fim = (
        db.query(TransactionsModel)
        .filter(TransactionsModel.user_id == user_id)
        .filter(TransactionsModel.transaction_date <= dt_fim)
        .order_by(TransactionsModel.transaction_date.desc(), TransactionsModel.id.desc())
        .first()
    )

    saldo_fim_periodo = float(tx_fim.running_balance) if (tx_fim and tx_fim.running_balance is not None) else 0.0

    return {
        "saldo_atual": saldo_atual,
        "saldo_fim_periodo": saldo_fim_periodo,
        "data_fim_periodo": dt_fim,
        "receitas_mes": receitas_mes,
        "despesas_mes": despesas_mes,
        "economia_mes": economia_mes,
        "pct_economia": pct_economia,
        "maior_despesa": maior_despesa,
    }

def get_dashboard_cashflow(db: Session, user_id: int, mes: int, ano: int) -> list[dict]:
    """
    Retorna a evolução diária do saldo consolidado (todas as contas),
    pegando o último running_balance de cada dia dentro do mês/ano.
    Formato: [{"data": date, "saldo": float}, ...]
    """
    dt_ini, dt_fim = _month_date_range(ano, mes)

    rows = (
        db.query(
            TransactionsModel.transaction_date,
            TransactionsModel.running_balance,
            TransactionsModel.id,
        )
        .filter(TransactionsModel.user_id == user_id)
        .filter(TransactionsModel.transaction_date >= dt_ini)
        .filter(TransactionsModel.transaction_date <= dt_fim)
        .order_by(TransactionsModel.transaction_date.asc(), TransactionsModel.id.asc())
        .all()
    )

    last_by_day: dict[date, float] = {}

    for tx_date, running_balance, _tx_id in rows:
        if running_balance is None or tx_date is None:
            continue

        # suporta Date ou DateTime
        d = tx_date.date() if isinstance(tx_date, datetime) else tx_date
        last_by_day[d] = float(running_balance)  # sobrescreve => fica o último do dia

    return [{"data": d, "saldo": last_by_day[d]} for d in sorted(last_by_day)]
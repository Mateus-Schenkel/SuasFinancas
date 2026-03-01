from fastapi import FastAPI
from backend.database import engine
from backend.models import Base

# Importar todos os routers
from backend.routers.auth_router import router as auth_router
from backend.routers.user_router import router as user_router
from backend.routers.account_router import router as account_router
from backend.routers.category_router import router as category_router
from backend.routers.transactions_router import router as transaction_router
from backend.routers.recurring_transactions_router import router as recurring_router
from backend.routers.financial_goal_router import router as goal_router
from backend.routers import dashboard_router

# Criar tabelas
Base.metadata.create_all(bind=engine)


app = FastAPI(title="Financial Control API")


# Registrar routers
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(account_router)
app.include_router(category_router)
app.include_router(transaction_router)
app.include_router(recurring_router)
app.include_router(goal_router)
app.include_router(dashboard_router.router)
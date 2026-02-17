from backend.routers import auth_router, account_router

app.include_router(auth_router.router)
app.include_router(account_router.router)





import models
from database import engine
from fastapi import FastAPI
from backend.routers.financial_goal_router import router

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(router)

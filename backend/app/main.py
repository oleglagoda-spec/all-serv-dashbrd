from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.accounts import router as accounts_router
from app.routes.dashboard import router as dashboard_router

app = FastAPI(title="Social Metrics Dashboard API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(accounts_router, prefix="/api/accounts")
app.include_router(dashboard_router, prefix="/api/dashboard")

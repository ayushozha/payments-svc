from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import accounts, admin, csv_export, db, payments


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.get_conn()
    yield


app = FastAPI(title="payments-svc", lifespan=lifespan)

app.include_router(payments.router)
app.include_router(accounts.router)
app.include_router(admin.router)
app.include_router(csv_export.router)


@app.get("/health")
def health():
    return {"status": "ok"}

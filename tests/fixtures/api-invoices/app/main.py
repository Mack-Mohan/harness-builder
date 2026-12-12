from fastapi import FastAPI

from app.routes import invoices, webhooks

app = FastAPI(title="Ledgerline")
app.include_router(invoices.router, prefix="/v1")
app.include_router(webhooks.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

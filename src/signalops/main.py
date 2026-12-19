
from fastapi import FastAPI

from signalops.api.v1.router import api_router


app = FastAPI(
    title="SignalOps API",
    description="AI-powered DevOps Incident Copilot",
    version="1.0.0",
)

app.include_router(
    api_router,
    prefix="/api/v1",
)


@app.get("/")
def root():
    return {"message": "SignalOps API is running"}

from fastapi import FastAPI
from app.api.routes import router as api_router
from app.core.config import settings
import uvicorn

app = FastAPI(title="Miri - Regulatory Risk Simulator")

app.include_router(api_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Miri API"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

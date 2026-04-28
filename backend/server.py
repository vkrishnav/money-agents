from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from routers.money_flow import router as money_flow_router

app = FastAPI(title="Money Agents API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3090", "http://127.0.0.1:3090"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(money_flow_router)


@app.get("/health")
def health():
    return {"status": "ok"}

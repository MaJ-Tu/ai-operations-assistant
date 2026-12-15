
from fastapi import FastAPI
from app.agents.assistant import run_agent
from pydantic import BaseModel
from app.agents.health_analyzer import analyze_server_health
from app.agents.llm_client import generate_ai_analysis
from app.tools.server_health import get_server_health
from app.logging_config import configure_logging

configure_logging()

class AgentRequest(BaseModel):
    request: str

app = FastAPI(
    title="AI Operations Assistant",
    description="Linux server health monitoring API",
    version="0.2.0"
)


@app.get("/")
def root():
    return {
        "message": "AI Operations Assistant is running"
    }


@app.get("/health")
def health():
    return get_server_health()


@app.get("/health/analysis")
def health_analysis():
    return analyze_server_health()


@app.get("/ai/analyze")
def ai_analyze():
    health_report = analyze_server_health()
    analysis = generate_ai_analysis(health_report)

    return {
        "server_status": health_report["status"],
        "analysis": analysis
    }
@app.post("/agent/ask")
def ask_agent(payload: AgentRequest):
    return run_agent(payload.request)

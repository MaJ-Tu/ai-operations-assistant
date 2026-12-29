from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import logging
import time

from fastapi import FastAPI,Request
from pydantic import BaseModel

from app.agents.assistant import run_agent
from app.agents.health_graph import run_health_graph
from app.agents.health_analyzer import analyze_server_health
from app.agents.llm_client import generate_ai_analysis
from app.tools.server_health import get_server_health
from app.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

class AgentRequest(BaseModel):
    request: str

app = FastAPI(
    title="AI Operations Assistant",
    description="Linux server health monitoring API",
    version="0.2.0"
)
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

templates = Jinja2Templates(directory="templates")
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()

    method = request.method
    path = request.url.path

    logger.info(
        "HTTP request started: %s %s",
        method,
        path
    )

    try:
        response = await call_next(request)

        duration = (time.perf_counter() - start_time) * 1000

        logger.info(
            "HTTP request completed: %s %s - Status: %s - Duration: %.2fms",
            method,
            path,
            response.status_code,
            duration
        )

        return response

    except Exception:
        logger.exception(
            "HTTP request failed: %s %s",
            method,
            path
        )
        raise

@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"request": request}
    )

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
@app.get("/agent/health-graph")
def agent_health_graph():
    logger.info("Starting LangGraph health workflow")

    result = run_health_graph()

    logger.info(
        "LangGraph health workflow completed: %s",
        result["analysis"]["status"]
    )

    return {
        "server_status": result["analysis"]["status"],
        "server_report": result["server_report"],
        "analysis": result["analysis"],
        "recommendations": result["recommendations"],
        "final_response": result["final_response"]
    }

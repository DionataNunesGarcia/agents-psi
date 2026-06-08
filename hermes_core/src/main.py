import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from .llm.ollama_client import OllamaClient
from .llm.openai_client import OpenAIClient
from .orchestrator import Orchestrator
from .state.redis_manager import RedisManager
from .tools.crisis_detector import CrisisDetector


class ProcessRequest(BaseModel):
    chat_id: int
    message: str


class ProcessResponse(BaseModel):
    response: str
    is_crisis: bool = False


class NotificationRequest(BaseModel):
    event_type: str
    details: dict[str, str]


class NotificationResponse(BaseModel):
    notification: str


class HealthResponse(BaseModel):
    status: str
    llm: bool = False
    redis: bool = False
    provider: str = ""


llm: OllamaClient | OpenAIClient | None = None
state: RedisManager | None = None
detector: CrisisDetector | None = None
orchestrator: Orchestrator | None = None


def create_llm():
    provider = os.getenv("LLM_PROVIDER", "openai-compatible")
    if provider == "ollama":
        host = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
        model = os.getenv("LLM_MODEL", "llama3.1:8b")
        return OllamaClient(host=host, model=model)
    base_url = os.getenv("LLM_BASE_URL", "http://127.0.0.1:11434/v1")
    api_key = os.getenv("LLM_API_KEY", "noop")
    model = os.getenv("LLM_MODEL", "opencode-go/deepseek-v4-flash")
    return OpenAIClient(base_url=base_url, api_key=api_key, model=model)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global llm, state, detector, orchestrator

    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = int(os.getenv("REDIS_PORT", "6379"))
    config_path = Path(os.getenv("CRISIS_CONFIG_PATH", "/app/config/crisis_patterns.yaml"))
    if not config_path.exists():
        alt = Path(__file__).parent.parent / "config" / "crisis_patterns.yaml"
        if alt.exists():
            config_path = alt

    llm = create_llm()
    state = RedisManager(host=redis_host, port=redis_port)
    detector = CrisisDetector(config_path)

    await llm.start()
    await state.connect()

    orchestrator = Orchestrator(llm=llm, state=state, detector=detector)

    yield

    await llm.stop()
    await state.disconnect()


app = FastAPI(
    title="Hermes Core — Swarm de Agentes",
    version="0.1.0",
    lifespan=lifespan,
)


@app.post("/process", response_model=ProcessResponse)
async def process_message(req: ProcessRequest):
    if not orchestrator:
        return ProcessResponse(response="Sistema não inicializado", is_crisis=False)

    is_crisis = detector.is_crisis(req.message) if detector else False
    response = await orchestrator.process_message(req.chat_id, req.message)

    return ProcessResponse(response=response, is_crisis=is_crisis)


@app.post("/notify", response_model=NotificationResponse)
async def notify(req: NotificationRequest):
    if not orchestrator:
        return NotificationResponse(notification="Sistema não inicializado")

    notification = await orchestrator.generate_notification(req.event_type, req.details)
    return NotificationResponse(notification=notification)


@app.get("/health", response_model=HealthResponse)
async def health():
    llm_ok = await llm.is_healthy() if llm else False
    redis_ok = state.client is not None if state else False
    provider = os.getenv("LLM_PROVIDER", "openai-compatible")
    return HealthResponse(
        status="ok" if llm_ok and redis_ok else "degraded",
        llm=llm_ok,
        redis=redis_ok,
        provider=provider,
    )

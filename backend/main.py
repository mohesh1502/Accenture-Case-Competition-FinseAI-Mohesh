import traceback
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.middleware.telemetry_middleware import TelemetryMiddleware
from app.routers import auth, kpis, investigation, insights, governance, feedback, telemetry, ask, scenarios, pipeline, data_explorer

app = FastAPI(
    title="FINSE AI",
    description="KPI Intelligence-to-Action Platform",
    version="1.0.0",
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    tb = traceback.format_exc()
    print(f"[UNHANDLED ERROR] {request.url.path}: {exc}\n{tb}")
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)[:300]}"},
    )

app.add_middleware(TelemetryMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(kpis.router)
app.include_router(investigation.router)
app.include_router(insights.router)
app.include_router(governance.router)
app.include_router(feedback.router)
app.include_router(telemetry.router)
app.include_router(ask.router)
app.include_router(scenarios.router)
app.include_router(pipeline.router)
app.include_router(data_explorer.router)


@app.on_event("startup")
async def startup_debug():
    import os
    from app.config import settings
    print(f"[STARTUP] CWD: {os.getcwd()}")
    print(f"[STARTUP] GOOGLE_API_KEY set: {bool(settings.GOOGLE_API_KEY)}")
    from llm.claude_client import client
    print(f"[STARTUP] Gemini client: {client}")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "FINSE AI"}

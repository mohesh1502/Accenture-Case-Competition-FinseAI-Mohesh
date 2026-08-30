import time
import uuid
import traceback
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class TelemetryMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        request.state.llm_calls = []  # accumulate LLM call metadata
        start = time.monotonic()

        try:
            response = await call_next(request)
        except Exception as e:
            print(f"[MIDDLEWARE ERROR] {request.url.path}: {e}")
            traceback.print_exc()
            raise

        latency_ms = int((time.monotonic() - start) * 1000)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Latency-Ms"] = str(latency_ms)
        return response

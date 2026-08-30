"""Google Gemini API client with telemetry."""
import time
from dataclasses import dataclass
from google import genai
from google.genai import types
from app.config import settings

# Configure client
client = genai.Client(api_key=settings.GOOGLE_API_KEY) if settings.GOOGLE_API_KEY else None

MODEL = "gemini-3.6-flash"

# Pricing (per million tokens) — Gemini 2.0 Flash
INPUT_COST = 0.10
OUTPUT_COST = 0.40
CACHE_READ_COST = 0.025


@dataclass
class LLMResponse:
    content: str
    model: str
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_creation_tokens: int
    cost_usd: float
    latency_ms: int
    purpose: str


# Backward compat alias
ClaudeResponse = LLMResponse


def compute_cost(input_tokens: int, output_tokens: int,
                 cache_read: int = 0, cache_creation: int = 0) -> float:
    return round(
        (input_tokens / 1_000_000) * INPUT_COST +
        (output_tokens / 1_000_000) * OUTPUT_COST +
        (cache_read / 1_000_000) * CACHE_READ_COST,
        6,
    )


def call_claude(system: str, user_message: str, purpose: str,
                request=None, max_tokens: int = 8000) -> LLMResponse:
    """Call Gemini. Function name kept for backward compat with existing code."""
    if not client:
        return LLMResponse(
            content='{"headline":"LLM unavailable","explanation_paragraphs":["API key not configured"],"key_drivers":[],"confidence_note":"N/A","data_as_of":"","generated_by":"none","evidence_ids":[]}',
            model=MODEL, input_tokens=0, output_tokens=0,
            cache_read_tokens=0, cache_creation_tokens=0,
            cost_usd=0.0, latency_ms=0, purpose=purpose,
        )

    start = time.monotonic()

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=system,
                max_output_tokens=max_tokens,
                temperature=0.3,
            ),
        )
    except Exception as e:
        error_msg = str(e)
        latency = int((time.monotonic() - start) * 1000)
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            content = '{"headline":"API Rate Limit Reached","explanation_paragraphs":["The Gemini API free tier quota (20 requests/day) has been exceeded. Please wait or upgrade your API plan."],"key_drivers":[],"confidence_note":"Rate limited","data_as_of":"N/A","generated_by":"none","evidence_ids":[]}'
        else:
            content = f'{{"headline":"LLM Error","explanation_paragraphs":["LLM call failed: {error_msg[:200]}"],"key_drivers":[],"confidence_note":"Error","data_as_of":"N/A","generated_by":"none","evidence_ids":[]}}'
        return LLMResponse(
            content=content, model=MODEL, input_tokens=0, output_tokens=0,
            cache_read_tokens=0, cache_creation_tokens=0,
            cost_usd=0.0, latency_ms=latency, purpose=purpose,
        )

    latency = int((time.monotonic() - start) * 1000)

    # Extract token usage
    usage = response.usage_metadata
    input_tok = usage.prompt_token_count if usage else 0
    output_tok = usage.candidates_token_count if usage else 0
    cached_tok = getattr(usage, 'cached_content_token_count', 0) or 0

    cost = compute_cost(input_tok, output_tok, cached_tok)

    content = response.text if response.text else ""

    result = LLMResponse(
        content=content,
        model=MODEL,
        input_tokens=input_tok,
        output_tokens=output_tok,
        cache_read_tokens=cached_tok,
        cache_creation_tokens=0,
        cost_usd=cost,
        latency_ms=latency,
        purpose=purpose,
    )

    # Log to request state if available
    if request and hasattr(request, "state") and hasattr(request.state, "llm_calls"):
        request.state.llm_calls.append({
            "model": MODEL,
            "input_tokens": input_tok,
            "output_tokens": output_tok,
            "cache_read_tokens": cached_tok,
            "cost_usd": cost,
            "purpose": purpose,
            "latency_ms": latency,
        })

    return result

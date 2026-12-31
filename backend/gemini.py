import os

import httpx

DEFAULT_URL = "https://generativelanguage.googleapis.com/v1beta/openai"


class ModelError(Exception):
    pass


def ask(model, prompt):
    """Return the reply and token counts for one prompt."""
    base_url = os.getenv("GEMINI_BASE_URL", DEFAULT_URL)
    try:
        response = httpx.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {os.environ['GEMINI_API_KEY']}"},
            json={"model": model, "messages": [{"role": "user", "content": prompt}]},
            timeout=60,
        )
    except httpx.TimeoutException:
        raise ModelError("The model took too long to reply")
    except httpx.HTTPError:
        raise ModelError("Could not reach the model")

    if response.status_code != 200:
        raise ModelError(f"HTTP {response.status_code}: {error_message(response)}")

    data = response.json()
    usage = data.get("usage") or {}
    input_tokens = usage.get("prompt_tokens") or 0
    # Thinking tokens are billed as output but only show up in the total
    output_tokens = max((usage.get("total_tokens") or 0) - input_tokens, 0)
    reply = data["choices"][0]["message"].get("content") or ""
    return reply, input_tokens, output_tokens


def error_message(response):
    try:
        body = response.json()
        body = body[0] if isinstance(body, list) else body
        return body["error"]["message"][:300]
    except (ValueError, KeyError, IndexError, TypeError):
        return response.reason_phrase
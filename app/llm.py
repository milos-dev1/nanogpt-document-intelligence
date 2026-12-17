"""Minimal NanoGPT client using the OpenAI-compatible chat-completions API."""
import httpx
from app import config

class ModelNotConfiguredError(RuntimeError):
    pass

async def answer_question(question: str, context: str, instruction: str = "") -> str:
    if not config.NANOGPT_API_KEY:
        raise ModelNotConfiguredError("NANOGPT_API_KEY is not configured")
    system = ("Answer using only the supplied document excerpts. If they do not contain the answer, "
              "say there is not enough information. Do not invent facts. Refer to [Source N] labels.")
    if instruction:
        system += " " + instruction
    payload = {"model": config.NANOGPT_MODEL, "temperature": 0.2, "messages": [
        {"role": "system", "content": system},
        {"role": "user", "content": f"Document excerpts:\n{context}\n\nQuestion: {question}"},
    ]}
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(config.NANOGPT_BASE_URL + "/chat/completions",
            headers={"Authorization": f"Bearer {config.NANOGPT_API_KEY}"}, json=payload)
        response.raise_for_status()
        data = response.json()
    try:
        content = data["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("empty model response")
        return content.strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("NanoGPT returned an unexpected response format") from exc

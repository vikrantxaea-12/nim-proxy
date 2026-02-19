import httpx
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse

app = FastAPI()

NIM_API_KEY = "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"
NIM_MODEL = "deepseek-ai/deepseek-v3_2"
NIM_BASE_URL = "https://integrate.api.nvidia.com/v1"

@app.post("/v1/chat/completions")
async def proxy(request: Request):
    body = await request.json()
    body["model"] = NIM_MODEL

    headers = {
        "Authorization": f"Bearer {NIM_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=120) as client:
        if body.get("stream"):
            async def stream_generator():
                async with client.stream(
                    "POST",
                    f"{NIM_BASE_URL}/chat/completions",
                    json=body,
                    headers=headers
                ) as r:
                    async for chunk in r.aiter_bytes():
                        yield chunk
            return StreamingResponse(stream_generator(), media_type="text/event-stream")
        else:
            r = await client.post(
                f"{NIM_BASE_URL}/chat/completions",
                json=body,
                headers=headers
            )
            return JSONResponse(r.json(), status_code=r.status_code)

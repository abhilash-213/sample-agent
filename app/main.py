import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import AzureOpenAI, OpenAIError

load_dotenv()
app = FastAPI(title="Azure OpenAI Chat Agent")
BASE = Path(__file__).resolve().parent
SYSTEM_PROMPT = "You are a helpful, accurate, concise chat assistant."

class Message(BaseModel):
    role: str
    content: str = Field(min_length=1, max_length=12000)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    history: list[Message] = Field(default_factory=list, max_length=20)

@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")

@app.post("/chat")
def chat(body: ChatRequest):
    key = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "").strip()
    version = os.getenv("AZURE_OPENAI_API_VERSION", "").strip()
    if not all([key, endpoint, deployment, version]) or key == "replace_with_your_key":
        raise HTTPException(status_code=503, detail="Configure Azure OpenAI credentials in .env")
    history = [dict(role=m.role, content=m.content) for m in body.history if m.role in ("user", "assistant")]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history, {"role": "user", "content": body.message}]
    try:
        client = AzureOpenAI(api_key=key, azure_endpoint=endpoint, api_version=version, timeout=30.0, max_retries=1)
        response = client.chat.completions.create(model=deployment, messages=messages)
        answer = response.choices[0].message.content or "No text response was returned."
        return {"reply": answer}
    except OpenAIError as exc:
        # Do not leak request URLs, headers, or credential-bearing error details to the browser.
        code = getattr(exc, "status_code", None)
        if code == 404:
            detail = "Deployment not found. Verify AZURE_OPENAI_DEPLOYMENT in Azure."
        elif code in (401, 403):
            detail = "Azure authentication/authorization failed. Check your key and resource."
        elif code == 429:
            detail = "Azure rate limit reached. Retry later."
        else:
            detail = "Azure OpenAI request failed. Check server logs and configuration."
        raise HTTPException(status_code=502, detail=detail) from exc

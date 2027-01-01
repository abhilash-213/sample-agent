# Azure OpenAI Chat Agent

A simple browser-based chat agent built with FastAPI and the Azure OpenAI Python SDK. The browser sends recent chat history with each request; chat is not persisted on disk.

## Requirements
- Python 3.10+
- Azure OpenAI API key, endpoint, API version, and **deployment name**

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` and replace `replace_with_your_key` with your key. Confirm `AZURE_OPENAI_DEPLOYMENT` is your **deployment name**; `gpt-4o` is a guess based on the model name.

## Run
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000 in your browser. API docs: http://127.0.0.1:8000/docs

## API test
```bash
curl -sS http://127.0.0.1:8000/chat -H 'Content-Type: application/json' -d '{"message":"Hello","history":[]}'
```

## Notes
- Do not commit `.env` or share your API key.
- The UI is for **local development**. It has no user authentication, rate limiting, or persistent session storage. Do not expose it publicly without these controls.
- If Azure returns `DeploymentNotFound`, check the deployment name in Azure AI Foundry / Azure portal.
- This is a conversational agent, not yet an MCP/tool-calling agent.

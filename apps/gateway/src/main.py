from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from .orchestrator import Orchestrator
import os

load_dotenv()

app = FastAPI(title="AI Gateway V4", version="4.0.0")
orchestrator = Orchestrator()

class TaskRequest(BaseModel):
    task: str

@app.get("/")
def health_check():
    return {"status": "ok", "service": "gateway", "version": "4.0.0"}

@app.get("/v1/models")
def list_models():
    # Placeholder for LiteLLM integration
    return {"data": [{"id": "hive-architect"}, {"id": "hive-worker"}, {"id": "hive-slm"}]}

@app.post("/v1/orchestrate")
async def orchestrate_task(request: TaskRequest):
    try:
        result = await orchestrator.decompose_and_delegate(request.task)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

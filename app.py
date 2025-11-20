import time
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional, Dict, Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage
from langchain_core.callbacks import UsageMetadataCallbackHandler

from agent.graph import graph, delete_thread
from agent.callbacks import AgentAnalyticsHandler


def get_current_timestamp():
    utc_plus_7 = timezone(timedelta(hours=7))
    now = datetime.now(utc_plus_7)
    return now.isoformat(timespec="seconds")


load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
logging_callback = AgentAnalyticsHandler("logs.jsonl")

###########
# Models #
########################################################################################


class ChatbotRequest(BaseModel):
    uuid: Optional[str] = "default"
    message: str


class ChatbotResponse(BaseModel):
    uuid: str
    timestamp: str
    messages: list[str]
    metadata: Dict[str, Any]


###########
# Routers #
########################################################################################


@app.get("/")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/v1/responses")
async def v1_responses(request: ChatbotRequest) -> ChatbotResponse:
    ts, start = get_current_timestamp(), time.perf_counter()

    callback = UsageMetadataCallbackHandler()
    config = {"configurable": {"thread_id": request.uuid,
                               "callbacks": [callback, logging_callback]}}
    output = await graph.ainvoke({"messages": [HumanMessage(request.message)]}, config)

    end = time.perf_counter()
    response = output["messages"][-1].content

    input_tokens, output_tokens, total_tokens = 0, 0, 0
    for model_name in callback.usage_metadata:
        input_tokens += callback.usage_metadata[model_name]["input_tokens"]
        output_tokens += callback.usage_metadata[model_name]["output_tokens"]
        total_tokens += callback.usage_metadata[model_name]["total_tokens"]

    return {
        "uuid": request.uuid,
        "timestamp": ts,
        "messages": [response],
        "metadata": {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency": (end - start)
        }
    }


########################################################################################

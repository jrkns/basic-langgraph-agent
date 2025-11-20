from langgraph.graph import StateGraph, MessagesState
from langgraph.graph import START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.runnables import RunnableConfig
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chat_models import init_chat_model

from agent.state import (
    SharedState
)
from agent.configuration import Configuration
from agent.prompts import (
    casual_response_system_instructions
)
from agent.utils import (
    get_current_datetime,
    get_current_location,
)


async def generate_final_answer(state: SharedState, config: RunnableConfig) -> SharedState:
    configurable = Configuration.from_runnable_config(config)

    llm = init_chat_model(
        configurable.model,
        model_provider=configurable.model_provider,
        thinking_budget=256,
    )

    llm = init_chat_model(
        "gemini-2.5-flash",
        model_provider="google_vertexai",
        thinking_budget=256,
    )

    formatted_prompt = casual_response_system_instructions.format(
        current_datetime=get_current_datetime(),
        current_location=get_current_location(),
        chatbot_name="Alice",
    )
    prompt_template = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                formatted_prompt,
            ),
            MessagesPlaceholder(variable_name="messages",
                                n_messages=configurable.max_messages_count),
        ]
    )

    prompt = prompt_template.invoke(state)
    response = await llm.ainvoke(prompt, config={"callbacks": configurable.callbacks})
    return {"messages": response}

# Create Agent Graph
memory = MemorySaver()
builder = StateGraph(state_schema=MessagesState, config_schema=Configuration)

builder.add_node("generate_final_answer", generate_final_answer)

builder.add_edge(START, "generate_final_answer")
builder.add_edge("generate_final_answer", END)

graph = builder.compile(name="basic-agent", checkpointer=memory)


def delete_thread(thread_id):
    global memory
    memory.delete_thread(thread_id)

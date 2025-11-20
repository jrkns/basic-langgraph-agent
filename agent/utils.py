from datetime import datetime

from langchain_core.messages import AnyMessage, AIMessage, HumanMessage


def get_current_datetime():
    return datetime.now().strftime("%A, %d %b %Y %H:%M:%S")


def get_current_location():
    return "อาคารเคพลัส (K+), แขวงวังใหม่ เขตปทุมวัน กรุงเทพมหานคร, ประเทศไทย"


def get_conversations(messages: list[AnyMessage]) -> str:
    """
    Get the research topic from the messages.
    """
    # check if request has a history and combine the messages into a single string
    if len(messages) == 1:
        conversations = messages[-1].content
    else:
        conversations = ""
        for message in messages:
            if isinstance(message, HumanMessage):
                conversations += f"User: {message.content}\n"
            elif isinstance(message, AIMessage):
                conversations += f"Assistant: {message.content}\n"
    return conversations

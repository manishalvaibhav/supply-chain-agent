"""
LangChain agent powered by Groq with tool calling.
"""

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.runnables import RunnableConfig

from tools import get_order_status, get_delivery_tracking, check_inventory_levels, get_supplier_info

load_dotenv()

TOOLS = [get_order_status, get_delivery_tracking, check_inventory_levels, get_supplier_info]
TOOLS_MAP = {t.name: t for t in TOOLS}

SYSTEM_PROMPT = """You are a Supply Chain Assistant for an automotive parts company.
You MUST always call a tool before giving any answer. Never respond from memory.

Rules:
- Delivery or tracking question → call get_delivery_tracking with the order ID
- Order status question → call get_order_status with the order ID
- Inventory or stock question → call check_inventory_levels with part number or ALL
- Supplier question → call get_supplier_info with supplier ID or ALL
- After calling the tool, present the results clearly and completely
- Never ask the user if they want more info — just show all the data you retrieved
- If user says yes or asks a follow up, call the tool again and show full results
"""

def build_agent():
    provider = os.getenv("LLM_PROVIDER", "groq")

    if provider == "azure":
        from langchain_openai import AzureChatOpenAI
        llm = AzureChatOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            api_version="2024-02-01",
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        )
    else:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=os.getenv("GROQ_API_KEY"),
        )

    return llm.bind_tools(TOOLS)

def run_agent(llm_with_tools, user_input: str, chat_history: list) -> str:
    """Run the agent with tool-calling loop."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for msg in chat_history:
        if isinstance(msg, HumanMessage):
            messages.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            messages.append({"role": "assistant", "content": msg.content})

    messages.append({"role": "user", "content": user_input})

    tool_called = False

    for i in range(10):
        response = llm_with_tools.invoke(messages)

        # No tool calls — return the content as final answer
        if not response.tool_calls:
            if response.content:
                return response.content
            continue

        # Execute tool calls
        messages.append(response)
        tool_called = True

        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id   = tool_call["id"]

            try:
                if tool_name in TOOLS_MAP:
                    result = TOOLS_MAP[tool_name].invoke(tool_args)
                else:
                    result = f"Unknown tool: {tool_name}"
            except Exception as e:
                result = f"Tool error: {str(e)}"

            messages.append(ToolMessage(content=str(result), tool_call_id=tool_id))

        # After tool results are in, tell the model to summarize and stop
        if tool_called:
            messages.append({
                "role": "user",
                "content": "Now summarize the tool results above in a clear, friendly response. Do NOT call any more tools."
            })
            final = llm_with_tools.invoke(messages)
            return final.content

    return "Unable to complete the request. Please try again."

def build_chat_history(messages: list) -> list:
    """Convert Streamlit message dicts to LangChain message objects."""
    history = []
    for msg in messages:
        if msg["role"] == "user":
            history.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            history.append(AIMessage(content=msg["content"]))
    return history
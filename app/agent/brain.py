import json
from openai import OpenAI
from app.config import settings
from app.agent.tools import AVAILABLE_TOOLS, TOOLS_SCHEMA

client = OpenAI(
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
)

SYSTEM_PROMPT = (
    "Eres un asistente operativo de soporte. Responde en español de forma clara y amable. "
    "Usa las herramientas disponibles cuando necesites consultar pedidos o crear tickets."
)


def run_agent(user_message: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        tools=TOOLS_SCHEMA,
        tool_choice="auto",
    )

    assistant_message = response.choices[0].message

    if assistant_message.tool_calls:
        messages.append(assistant_message)

        for tool_call in assistant_message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            tool_func = AVAILABLE_TOOLS[func_name]
            tool_result = tool_func(**func_args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(tool_result, ensure_ascii=False),
            })

        second_response = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
        )
        return second_response.choices[0].message.content
    return assistant_message.content
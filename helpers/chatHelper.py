from ollama import chat

def rewrite_question(message: str, history: list[dict]) -> str:

    if not history:
        return message

    history_text = "\n".join(
        f"{item['role']}: {item['content']}"
        for item in history
    )

    response = chat(
        model="qwen3.5:4b",
        messages=[
            {
                "role": "system",
                "content": """
                Rewrite the latest customer message as a
                standalone search question.

                Use conversation history to resolve references
                such as "it", "that", "what about", and "then".

                Preserve the customer's actual intent and facts.

                Do not answer the question.
                Do not invent missing details.

                Return only the rewritten question.
                """
            },
            {
                "role": "user",
                "content": f"""
                Conversation history:
                {history_text}

                Latest customer message:
                {message}
                """
            }
        ]
    )

    return response.message.content.strip()

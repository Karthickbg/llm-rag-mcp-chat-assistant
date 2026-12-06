def is_greeting(message: str) -> bool:
    greetings = {
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    }

    return message.strip().lower().rstrip("!.,") in greetings
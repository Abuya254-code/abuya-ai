class AbuyaAIEngine:

    def __init__(self):
        self.name = "Abuya AI"
        self.version = "0.1.0"

    def generate_reply(self, message):
        message = message.strip()

        if not message:
            return "Please enter a message."

        text = message.lower()

        if "hello" in text or "hi" in text:
            return "Hello! Welcome to Abuya AI."

        if "your name" in text:
            return "I am Abuya AI, your independent AI assistant."

        if "help" in text:
            return "I am here to help you."

        return (
            "Abuya AI received your message: "
            + message
            + ". My language model is not connected yet."
        )


abuya_engine = AbuyaAIEngine()


def generate_reply(message):
    return abuya_engine.generate_reply(message)
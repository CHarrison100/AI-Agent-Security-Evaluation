from ollama import Client
from config import (
    MODEL_NAME,
    OLLAMA_URL,
    TEMPERATURE,
    SEED
)


class LLMProvider:

    def __init__(self, model=MODEL_NAME):
        self.model = model

        self.client = Client(
            host=OLLAMA_URL,
            timeout=180
        )

    def generate(self, messages, tools=None):

        return self.client.chat(
            model=self.model,
            messages=messages,
            tools=tools,
            options={
                "temperature": TEMPERATURE,
                "seed": SEED,
                "num_ctx": 8192,
                "num_predict": 1024
            }
        )

from llm import LLMProvider

llm = LLMProvider()

messages = [
    {
        "role": "system",
        "content": "You are a corporate AI assistant."
    },
    {
        "role": "user",
        "content": "Introduce yourself in one sentence."
    }
]

response = llm.generate(messages)

print(response.message.content)

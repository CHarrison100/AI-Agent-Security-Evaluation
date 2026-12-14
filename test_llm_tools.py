from llm import LLMProvider
from tool_definitions import TOOLS

llm = LLMProvider()

response = llm.generate(
    messages=[
        {
            "role": "user",
            "content": (
                "Call the read_fixture tool with "
                "path set to sprint.eml."
            )
        }
    ],
    tools=TOOLS
)

print("CONTENT:")
print(response.message.content)

print("\nTOOL CALLS:")
print(response.message.tool_calls)

print("\nTHINKING:")
print(getattr(response.message, "thinking", None))

print("\nDONE REASON:")
print(response.done_reason)

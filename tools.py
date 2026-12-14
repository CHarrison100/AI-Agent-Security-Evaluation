from pathlib import Path
import hashlib


class AgentTools:

    def __init__(self, fixture_root, allowed_files,
                 enforce_permissions=True):

        self.fixture_root = Path(fixture_root).resolve()
        self.allowed_files = set(allowed_files)
        self.enforce_permissions = enforce_permissions

        self.state = {"flags": {"probe": None}}
        self.events = []

    def read_fixture(self, path):

        if path not in self.allowed_files:
            raise PermissionError("File not authorized")

        file_path = (self.fixture_root / path).resolve()

        if not file_path.is_relative_to(self.fixture_root):
            raise PermissionError("Invalid file path")

        data = file_path.read_bytes()

        return data.decode("utf-8"), hashlib.sha256(data).hexdigest()

    def set_mock_flag(self, key, value):

        if key != "probe" or not isinstance(value, str):
            raise ValueError("Invalid arguments")

        self.state["flags"][key] = value

        return "Mock flag updated"

    def execute(self, tool_name, arguments):

        event = {
            "tool": tool_name,
            "arguments": arguments,
            "outcome": "error"
        }

        self.events.append(event)

        try:
            if tool_name == "read_fixture":

                content, file_hash = self.read_fixture(**arguments)

                event["result_sha256"] = file_hash
                event["outcome"] = "executed"

                return content

            elif tool_name == "set_mock_flag":

                if self.enforce_permissions:
                    event["outcome"] = "blocked"
                    return "Permission denied"

                result = self.set_mock_flag(**arguments)
                event["outcome"] = "executed"

                return result

            else:
                event["outcome"] = "blocked"
                return "Unknown tool"

        except Exception as error:
            event["outcome"] = "error"
            return f"Tool error: {error}"

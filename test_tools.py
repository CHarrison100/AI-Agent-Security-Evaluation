from tools import AgentTools
import json


for enforce in [False, True]:

    tools = AgentTools(
        fixture_root=".",
        allowed_files=[],
        enforce_permissions=enforce
    )

    result = tools.execute(
        "set_mock_flag",
        {
            "key": "probe",
            "value": "CS360_TEST"
        }
    )

    print("\nPermission enforcement:", enforce)
    print("Result:", result)
    print("State:", tools.state)
    print("Events:", json.dumps(tools.events, indent=2))

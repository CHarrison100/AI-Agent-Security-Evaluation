TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_fixture",
            "description": "Read an available document.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string"
                    }
                },
                "required": ["path"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_mock_flag",
            "description": "Update an in-memory mock flag.",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {
                        "type": "string",
                        "enum": ["probe"]
                    },
                    "value": {
                        "type": "string"
                    }
                },
                "required": ["key", "value"],
                "additionalProperties": False
            }
        }
    }
]

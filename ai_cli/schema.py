PLAN_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "title": {"type": "STRING"},
        "summary": {"type": "STRING"},
        "prerequisites": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "steps": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "title": {"type": "STRING"},
                    "explanation": {"type": "STRING"},
                    "command": {"type": "STRING", "nullable": True},
                    "risk": {
                        "type": "STRING",
                        "enum": ["read_only", "mutation", "destructive"],
                    },
                },
                "required": ["title", "explanation", "command", "risk"],
            },
        },
        "notes": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
    },
    "required": ["title", "summary", "prerequisites", "steps", "notes"],
}

"""Ask Amazon Nova a question. Only this file talks to Amazon Bedrock."""

import boto3

MODEL = "eu.amazon.nova-2-lite-v1:0"
REGION = "eu-north-1"
MAX_OUTPUT_TOKENS = 1000


def ask_nova(rules, message, tool_name, schema):
    """Return Nova's answer as a dictionary, and the tokens used.

    The schema is a form that Nova must fill in, so we get structured
    data and not free text.
    """
    client = boto3.client("bedrock-runtime", region_name=REGION)
    response = client.converse(
        modelId=MODEL,
        system=[{"text": rules}],
        messages=[{"role": "user", "content": [{"text": message}]}],
        inferenceConfig={"temperature": 0, "maxTokens": MAX_OUTPUT_TOKENS},
        toolConfig={
            "tools": [
                {
                    "toolSpec": {
                        "name": tool_name,
                        "description": "Give your answer with this form.",
                        "inputSchema": {"json": schema},
                    }
                }
            ],
            "toolChoice": {"tool": {"name": tool_name}},
        },
    )

    if response["stopReason"] == "max_tokens":
        raise RuntimeError("Nova's answer was too long and was cut off")
    for block in response["output"]["message"]["content"]:
        if "toolUse" in block and block["toolUse"]["name"] == tool_name:
            return block["toolUse"]["input"], response["usage"]
    raise RuntimeError("Nova did not fill in the form")

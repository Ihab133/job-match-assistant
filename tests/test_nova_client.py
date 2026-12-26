import unittest
from unittest.mock import patch

from backend.ai import nova_client


def fake_response(content, stop_reason="tool_use"):
    return {
        "stopReason": stop_reason,
        "output": {"message": {"role": "assistant", "content": content}},
        "usage": {"inputTokens": 100, "outputTokens": 20, "totalTokens": 120},
    }


# "patch" replaces boto3.client with a fake, so no test uses AWS.
@patch("backend.ai.nova_client.boto3.client")
class NovaClientTest(unittest.TestCase):
    def ask(self):
        return nova_client.ask_nova("rules", "message", "my_form", {"type": "object"})

    def test_sends_the_right_settings_and_returns_the_form(self, fake_client):
        converse = fake_client.return_value.converse
        form = {"toolUse": {"toolUseId": "1", "name": "my_form", "input": {"a": 1}}}
        converse.return_value = fake_response([{"text": "Hello"}, form])

        answer, tokens = self.ask()

        self.assertEqual(answer, {"a": 1})
        self.assertEqual(tokens["inputTokens"], 100)
        fake_client.assert_called_with("bedrock-runtime", region_name="eu-north-1")
        sent = converse.call_args.kwargs
        self.assertEqual(sent["modelId"], "eu.amazon.nova-2-lite-v1:0")
        self.assertEqual(
            sent["inferenceConfig"], {"temperature": 0, "maxTokens": 1000}
        )
        self.assertEqual(
            sent["toolConfig"]["toolChoice"], {"tool": {"name": "my_form"}}
        )

    def test_answer_without_form_is_an_error(self, fake_client):
        fake_client.return_value.converse.return_value = fake_response(
            [{"text": "Hello"}], "end_turn"
        )

        with self.assertRaisesRegex(RuntimeError, "did not fill in the form"):
            self.ask()

    def test_cut_off_answer_is_an_error(self, fake_client):
        fake_client.return_value.converse.return_value = fake_response([], "max_tokens")

        with self.assertRaisesRegex(RuntimeError, "cut off"):
            self.ask()


if __name__ == "__main__":
    unittest.main()

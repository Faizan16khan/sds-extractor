"""extract_fields, tested with a fake client: no API key, no cost, no network."""

import base64
import json
from types import SimpleNamespace

from sds.extract import extract_fields
from sds.schema import SCHEMA

ANSWER = {"product_name": "Lithium carbonate", "cas_number": "554-13-2", "signal_word": "Warning",
          "un_number": None, "melting_point_c": 723, "ph": 11.6}


class FakeClient:
    """Stands in for anthropic.Anthropic(): records the request and returns a canned reply."""

    def __init__(self):
        self.request = None
        self.messages = self   # so client.messages.create(...) works

    def create(self, **kwargs):
        self.request = kwargs
        return SimpleNamespace(
            content=[SimpleNamespace(type="thinking", thinking="..."),          # skipped
                     SimpleNamespace(type="text", text=json.dumps(ANSWER))],
            usage=SimpleNamespace(input_tokens=1200, output_tokens=80),
        )


def test_sends_pdf_and_schema_and_parses_answer(tmp_path):
    pdf = tmp_path / "sheet.pdf"
    pdf.write_bytes(b"%PDF-1.4 fake")
    client = FakeClient()

    fields, usage = extract_fields(client, pdf, "claude-haiku-5-5")

    document = client.request["messages"][0]["content"][0]
    assert document["type"] == "document"
    assert base64.b64decode(document["source"]["data"]) == b"%PDF-1.4 fake"
    assert client.request["output_config"]["format"]["schema"] == SCHEMA
    assert fields == ANSWER
    assert usage == {"input_tokens": 1200, "output_tokens": 80}

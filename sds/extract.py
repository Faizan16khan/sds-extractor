"""Send one SDS PDF to Claude and get the six fields back as a Python dict."""

import base64
import json
from pathlib import Path

from sds.schema import SCHEMA

# The same rules are in data/LABELING.md, so the model and the human labeller follow identical rules.
INSTRUCTIONS = """You are reading a chemical Safety Data Sheet (SDS). Extract these fields exactly as the sheet states them:
- product_name: the product name in Section 1.
- cas_number: the CAS number of the chemical the product is named after (Section 1 or 3), never the CAS number of water. For example, for hydrochloric acid give the CAS number of hydrogen chloride. null if the sheet gives none.
- signal_word: the GHS signal word in Section 2: Danger, Warning, or None if the sheet shows no signal word (for example "not a hazardous substance").
- un_number: the UN number in Section 14, digits only (UN1234 -> 1234). If any transport mode (DOT, IMDG, IATA, ADR) gives a UN number, use it. null only if every mode says not regulated, or none is given.
- melting_point_c: the number on the melting point (or melting point/freezing point) line in Section 9, in degrees C, even if the line says it decomposes. If a range, give the lower bound. If only degrees F is given, convert to C. If written as "<X", ">X" or "approx. X", give X. null if not given.
- ph: the pH in Section 9. If a range, give the lower bound. If written as "<X", ">X" or "approx. X", give X. null if not given or not applicable.
Do not guess: if the sheet does not state a value, use null."""


def pdf_to_block(pdf_path):
    """Read a PDF from disk and wrap it as a 'document' content block (base64-encoded)."""
    data = base64.standard_b64encode(Path(pdf_path).read_bytes()).decode("utf-8")
    return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}}


def extract_fields(client, pdf_path, model, max_tokens=4096):
    """Ask the model for the six fields of one SDS.

    `client` is passed in (not created here) so tests can hand in a fake client and no real API call is made.
    Returns (fields, usage): fields is a dict matching SCHEMA, usage holds the token counts for cost tracking.
    """
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": [pdf_to_block(pdf_path), {"type": "text", "text": INSTRUCTIONS}]}],
        output_config={"format": {"type": "json_schema", "schema": SCHEMA}},
    )
    # The JSON answer is in the text block. Skip any other blocks (for example the model's thinking).
    text = next(block.text for block in response.content if block.type == "text")
    fields = json.loads(text)
    usage = {"input_tokens": response.usage.input_tokens, "output_tokens": response.usage.output_tokens}
    return fields, usage

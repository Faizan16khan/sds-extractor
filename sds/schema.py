"""The fields we pull out of every safety data sheet (SDS), and the JSON schema the model must follow.

The model's answer is forced to match SCHEMA (structured outputs), so every response has exactly
these six fields with the right types. "null" means the sheet doesn't state that value.
"""

FIELDS = ["product_name", "cas_number", "signal_word", "un_number", "melting_point_c", "ph"]

SCHEMA = {
    "type": "object",
    "properties": {
        "product_name": {
            "type": "string",
            "description": "Product name as written in Section 1.",
        },
        "cas_number": {
            "type": ["string", "null"],
            "description": "CAS number of the chemical the product is named after (Section 1 or 3), never water. null if none.",
        },
        "signal_word": {
            "type": "string",
            "enum": ["Danger", "Warning", "None"],
            "description": "GHS signal word from Section 2. 'None' if the sheet shows no signal word.",
        },
        "un_number": {
            "type": ["string", "null"],
            "description": "UN number from Section 14 (any transport mode), digits only, e.g. 1234. null if not regulated.",
        },
        "melting_point_c": {
            "type": ["number", "null"],
            "description": "Number on the melting point line in Section 9, in degrees C. Lower bound if a range. null if not given.",
        },
        "ph": {
            "type": ["number", "null"],
            "description": "pH from Section 9. Lower bound if a range. null if not given or not applicable.",
        },
    },
    "required": FIELDS,
    "additionalProperties": False,
}

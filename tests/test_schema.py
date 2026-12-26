"""The schema the model must follow."""

from sds.schema import FIELDS, SCHEMA


def test_every_field_is_required_and_nothing_extra_allowed():
    assert set(SCHEMA["properties"]) == set(FIELDS)
    assert SCHEMA["required"] == FIELDS
    assert SCHEMA["additionalProperties"] is False

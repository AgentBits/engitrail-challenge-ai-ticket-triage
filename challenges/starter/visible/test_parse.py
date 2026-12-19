from triage import Triage, parse_reply


def test_parses_a_fenced_reply():
    text = 'Sure!\n```json\n{"category": "delivery", "urgency": "high", "summary": " Parcel lost. "}\n```'
    assert parse_reply(text) == Triage("delivery", "high", "Parcel lost.")

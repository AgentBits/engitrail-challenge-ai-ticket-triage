import json

from triage import SYSTEM_PROMPT, Example, build_prompt

EXAMPLES = [
    Example("Where is my parcel?", "delivery", "normal", "Asks where a parcel is."),
    Example("You charged me twice!", "billing", "high", "Charged twice for one order."),
]


def test_prompt_puts_examples_then_the_ticket():
    request = build_prompt("I can't log in", EXAMPLES)
    assert request.system == SYSTEM_PROMPT
    assert request.temperature == 0
    roles = [m.role for m in request.messages]
    assert roles == ["user", "assistant", "user", "assistant", "user"]
    # billing comes before delivery: the examples follow CATEGORIES.
    assert request.messages[0].content == "<ticket>You charged me twice!</ticket>"
    assert json.loads(request.messages[1].content) == {
        "category": "billing",
        "urgency": "high",
        "summary": "Charged twice for one order.",
    }
    assert request.messages[-1].content == "<ticket>I can't log in</ticket>"

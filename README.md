# EngiTrail AI challenge: Ticket triage (Python)

A practice challenge from the [EngiTrail](https://engitrail.com) AI track. Level: **Beginner**.
Interview type: **coding**. Language: **Python**.

## The problem

Parcelly's support inbox gets 400 tickets a day, and someone sorts them by hand: billing, delivery,
account or other, and how urgent each one is. The team wants a model to do the first pass, but
models make things up and sometimes answer in the wrong shape. Nothing reaches the team unless it
has been checked.

Build `src/triage.py`:

- `build_prompt` shows the model a few labelled examples (**few-shot prompting**), then the ticket.
- `parse_reply` turns the model's answer into a `Triage`, and refuses anything that breaks the
  rules.
- `Triager.triage` asks the model, retries once with the reason when the answer is bad, and hands
  the ticket to a person after a second bad answer.
- `Triager.usage` and `total_cost` keep track of what the calls cost.

`src/model_client.py` is already built. The tests run a **fake model endpoint** on your machine
(`tests/support/fake_model.py`), so you don't need a paid account.

## Learn first

New to some of these? Each one is a short read, and you'll use all of them:

- **Python:** functions and type hints, `dataclasses`, exceptions (`raise`, `try`/`except`), the
  `json` module, and a virtual environment (`python -m venv`).
- **Testing:** `pytest` (a test is a function named `test_…` that uses `assert`).
- **AI:** what a token is, what temperature does (0 = the most repeatable answer), few-shot
  prompting, asking for structured output (JSON), and why you check a model's output instead of
  trusting it.
- **Cost:** model APIs charge per million input and output tokens.

## Constraints

- No new dependencies: call the model with `ModelClient.send` from `src/model_client.py`.
- The ticket goes between `<ticket>` and `</ticket>`, with `&`, `<` and `>` escaped, so a ticket
  can never close its own tags or pose as instructions.
- Examples are ordered by `CATEGORIES`; each is a user message (the ticket) and an assistant
  message (its JSON), in that order.
- Ask at temperature 0. Retry at most once, and only for a reply `parse_reply` refuses.
- Keep the names and types in `src/triage.py` unchanged.

## Done means

- `build_prompt` sends the system prompt, the examples in `CATEGORIES` order, then the ticket, all
  escaped.
- `parse_reply` reads JSON in a ```` ```json ```` fence or surrounded by chatter, and refuses an
  unknown category or urgency, a blank or over-long summary, or no JSON object with `TriageError`.
- A bad reply gets one retry carrying the bad reply and why it was refused; a second bad reply
  returns a `Triage` with `category="other"` and `needs_human=True`.
- An empty ticket raises `ValueError` and sends nothing; a failed call records no usage.
- `usage()` has one entry per answered call (retries too), and `total_cost` adds them up at the
  given prices.
- The starter tests and the template's own tests pass.

## Getting started

You need [Python](https://www.python.org/downloads/) 3.12 or newer and Git. Then:

```sh
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest                           # the starter tests fail until you build triage.py
```

`requirements.txt` pins every package with its hash. To add one, change the list and regenerate it
with `pip-compile --generate-hashes`.

To look at the fake endpoint by hand, run `python -m tests.support.fake_model`. It prints the two
`export` lines that point your code at it.

1. On GitHub, click **Use this template** to make your own copy of this repository.
2. In EngiTrail, open the challenge and connect your copy.
3. Plan your approach on the challenge's Plan board, then build it on the branch EngiTrail
   creates and open a pull request.

When you've finished, be ready to explain why the examples help the model, why the ticket is
escaped, why you check the reply instead of trusting it, what the retry costs, and when a person
should take over.

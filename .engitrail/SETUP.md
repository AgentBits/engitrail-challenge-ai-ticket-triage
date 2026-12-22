# Ticket triage (Python)

Everything runs on your computer. The tests talk to a fake model endpoint that starts inside the
test run, so you don't need an API key or a paid account.

## Before you start

- [Python 3.12 or newer](setup:python)
- [Git](setup:git)

## Install

Work in a virtual environment, so the packages stay inside this folder.

### macOS

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Debian or Ubuntu, if `python3 -m venv` says "ensurepip is not available", install the venv
package first: `sudo apt install python3-venv`.

### Windows

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the tests

With the virtual environment active:

```sh
pytest
```

On a fresh copy you should see **3 failed, 1 passed**. The three starter tests in
`challenges/starter/visible/` fail with `NotImplementedError: ... isn't built yet` until you
build `src/triage.py`. That's the starting point, not a broken setup. The one that passes is the
template's own test in `tests/`, and it should keep passing.

## Try the fake model by hand

```sh
python -m tests.support.fake_model
```

It prints two `export` lines and keeps running until you press Ctrl+C. Run those lines in a
second terminal to point `ModelClient` at it. In PowerShell, set them as
`$env:MODEL_BASE_URL = "http://127.0.0.1:<port>"` and `$env:MODEL_API_KEY = "fake-key"`, with the
port it printed. The port is different each time.

## If something goes wrong

- **`pytest: command not found` or `No module named pytest`:** the virtual environment isn't
  active in this terminal. Run the activate line from Install again, then `pytest`.
- **`error: externally-managed-environment`** (Debian, Ubuntu and some Homebrew Pythons): pip
  was run outside the virtual environment. Create and activate `.venv` first.
- **`python: command not found`** on macOS or Linux: use `python3`.

# Order Status AI Assistant

A small command-line chatbot that answers questions about customer orders. It uses the
Google Gemini API with **function calling** (tool use) to look up real order data from a
local JSON file instead of guessing.

## How it works

```
you ──▶ main.py ──▶ Gemini (with lookup_order_status tool declared)
                        │
                        ├─ no tool needed ──▶ answer ──▶ you
                        │
                        └─ wants data ──▶ function_calls
                                              │
                                              ▼
                                     tools/order_tools.py
                                     reads data/orders.json
                                              │
                                              ▼
                             result sent back to Gemini ──▶ answer ──▶ you
```

Automatic function calling is **disabled** on the first request, so the app handles the
tool call loop itself:

1. Send your question to the model with the tool declared.
2. If the model returns a `function_call`, run the matching Python function.
3. Send the function result back to the model as a `function_response`.
4. Print the final text answer.

## Project structure

| Path | Purpose |
| --- | --- |
| `main.py` | Entry point: CLI loop, tool declaration, model call + function-call handling |
| `config.py` | Loads `.env` and creates the shared `genai` client |
| `tools/__init__.py` | Exposes tools as a package (`from tools import lookup_order_status`) |
| `tools/order_tools.py` | `lookup_order_status()` — reads orders from `data/orders.json` |
| `data/orders.json` | Mock order database (order ID → status + customer) |
| `.env` | Your secret `GEMINI_API_KEY` (not committed) |
| `.env.example` | Template showing which variable is required |
| `requirements.txt` | Pinned dependencies |
| `.gitignore` | Ignores `.venv/`, `__pycache__/`, `.env`, IDE folders |

## Requirements

- Python 3.9+
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows (PowerShell / CMD)
source .venv/bin/activate     # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
copy .env.example .env        # Windows
cp .env.example .env          # macOS / Linux
```

Then open `.env` and fill in the key:

```env
GEMINI_API_KEY=your_api_key_here
```

## Usage

Run from the **project root** — the tools load `data/orders.json` with a relative path,
so the script must be started from the same directory level.

```bash
python main.py
```

Example session:

```
==============================
   Check Orders
==============================
you: where is order A123?
AI:
Order A123 has been shipped to John.

you: what about B456?
AI:
Order B456 is still being processed for Alice.

you: quit
bye
```

Type `quit` (or press Ctrl+C) to exit. Empty input re-prompts.

### Sample order IDs

| Order ID | Status | Customer |
| --- | --- | --- |
| `A123` | Shipped | John |
| `B456` | Processing | Alice |
| `C789` | Delivered | Michael |
| `D101` | Cancelled | Sarah |
| `E202` | Pending | David |

Asking about an unknown ID (e.g. `Z999`) returns `{"error": "order not found"}`, which
the model relays back to you.

## Configuration

| Setting | Where | Current value |
| --- | --- | --- |
| Model | `main.py` → `MODEL` | `gemini-3.5-flash-lite` |
| API key | `.env` → `GEMINI_API_KEY` | required (script raises `ValueError` if missing) |
| Order data | `data/orders.json` | 5 sample orders |

### Adding a new tool

1. Write a plain Python function that takes typed arguments and returns JSON-serializable
   data (e.g. in `tools/order_tools.py`).
2. Export it from `tools/__init__.py`.
3. Add a `types.FunctionDeclaration` describing it and include it in the `types.Tool`.
4. Register it in the `available_tools` dict in `main.py`.

The description and parameter schema matter — they are how the model decides when to
call the tool.

## Notes and limitations

- **Data is in-memory and mocked.** Orders are read once at import time; edits to
  `data/orders.json` require a restart. There is no real database.
- **No conversation memory.** Each question is handled independently — the model only
  sees the current turn (plus the tool result). Follow-ups like "and the customer?" won't
  carry context unless the question is self-contained.
- **Only the first function call is handled.** If the model requests several tool calls
  in one response, only `response.function_calls[0]` is executed.
- **Relative data path.** Running the script from another directory will fail to load
  `data/orders.json`.
- Never commit `.env` — it's already listed in `.gitignore`.

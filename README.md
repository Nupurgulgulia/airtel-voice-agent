# Airtel internet support voice agent ("Aisha")

Inbound Bolna voice agent for the Mesa School MRS #4 case study: a customer calls Airtel support because their internet stopped. Aisha verifies the caller, finds the cause with four API tools, and gives one clear next step: outage ETA, data used up, a self-fix, a ticket read back slowly, or a handoff to a human colleague (simulated: Aisha says the reason and a one-line summary, then the call ends; no real transfer is placed, as agreed with the invigilators).

> Case study for Mesa School. Mock API and mock data. Not affiliated with or endorsed by Airtel.

## Links
- **Pitch deck:** [docs/deck.html](docs/deck.html) (published on GitHub Pages)
- **Eval set (test cases):** [eval/eval_set.md](eval/eval_set.md)
- **Test log (pass/fail, latency):** [eval/test_log.md](eval/test_log.md)
- **Web call link:** https://nupurgulgulia.github.io/airtel-voice-agent/call.html

## What is in this repo (the "one pager" folder)
| File | What it is |
|---|---|
| `agent/prompt.md` | The system prompt: rules, call flow, and the Hinglish script in Roman letters (with an English line for English-only callers) |
| `agent/script_hinglish.md` | The author's Hindi script in English letters, used word for word in the prompt |
| `agent/tools/*.json` | The 4 API tools (verify_account, check_outage, run_line_test, raise_ticket), in the brief's paste-into-Bolna format. `${...}` values are filled from a local `.env` that is never committed. |
| `agent/config.json` | Agent settings: LLM, speech-to-text, text-to-speech, English + Hindi |
| `scripts/deploy.py` | Standard-library script that creates/updates the agent through the Bolna API |
| `eval/` | Eval set and test log |
| `docs/deck.html` | 10-slide pitch deck |

## Stack
- **Speech to text:** Sarvam `saaras:v4` (calls open in Hindi; Bolna switches to English automatically if the caller speaks English)
- **LLM:** OpenAI `gpt-4.1-mini`, temperature 0.2, short replies
- **Text to speech:** Sarvam `bulbul:v3`, voice Suhani (English and Hindi)
- **Tools:** mock Airtel API (`/v1/telecom/accounts`, `/outages`, `/line-test`, `/tickets`) with `X-Mesa-Soft-Errors: 1` so error messages reach the agent
- **Handoff:** simulated in the prompt (reason + summary), then Bolna prompt-based hangup (`hangup_after_LLMCall` + `call_cancellation_prompt`) ends the call

## Call flow
Greet (says it is an AI) → mobile number, read back digit by digit → last 4 digits → `verify_account` →
data used up? say so, offer human (no line test) → `check_outage` with the verified pincode → outage? say cause and fix time (no line test, no ticket unless asked) → `run_line_test` → read self-fix → still down? read summary, wait for a **clear yes** → `raise_ticket` with the recommended priority → read the ticket ID one character at a time.

Guardrails: verify before revealing anything; one retry on wrong last 4, then a human; "maybe" is not yes; one ticket per call; never invent data; a failure line and handoff after a tool fails twice; emergency → tell caller to call 112 and end; refuses prompt injection.

## Run it yourself
1. Create `.env` with `BOLNA_API_KEY=...`, `MESA_API_KEY=...`, `MESA_BASE_URL=https://api-production-ace1b4c4.up.railway.app/v1`
2. `python scripts/deploy.py` (creates the agent the first time, updates it after that)

# Aisha — one-pager files

Airtel internet support voice agent on Bolna (agent `9c207c70-dfb7-4a34-b442-9b0cd3104a5c`), version tagged `stable`.

| File | What it is |
|---|---|
| `prompt.md` | Aisha's full system prompt (Roman Hinglish + English script lines) |
| `tools/*.json` | The four tools: verify_account, check_outage, run_line_test, raise_ticket (the human handoff is simulated: reason + summary, then the call ends) |
| `test_log.md` | Every chat and voice test, PASS and FAIL, with causes and fixes |

Status: logic passes in chat. Taking a spoken mobile number on voice is not yet reliable (see the final round in `test_log.md`). Measured latency on 5 voice calls (73 turns): median 1.47 s, p95 3.7 s (small sample), worst 14.6 s.

Call page: https://nupurgulgulia.github.io/airtel-voice-agent/call.html · Deck: https://nupurgulgulia.github.io/airtel-voice-agent/docs/deck.html

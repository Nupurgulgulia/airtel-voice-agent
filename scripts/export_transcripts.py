"""Export every voice call (caller lines in Roman letters) to Aisha into docs/transcripts.json for the call page.

Run after each test call:  python scripts/export_transcripts.py
Reads the Bolna key from .env (never printed). Hides any phone number that is
not a mock test number (test numbers start 91000) and any non-test last-4 digits.
"""
import json, re, urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from roman import roman

ROOT = Path(__file__).resolve().parent.parent
env = dict(l.strip().split('=', 1) for l in open(ROOT / '.env', encoding='utf-8') if '=' in l and not l.startswith('#'))
KEY = next(v.strip().strip('"\'') for k, v in env.items() if k.lower() == 'bolna_api_key')
AGENT = (ROOT / '.agent_id').read_text().strip()
TEST_LAST4 = {'4821', '1137', '3388', '0000'}

# What each call taught Aisha (shown on the page and mirrored in the prompt's LESSONS section).
LESSONS = {
    '7d7442b5': ['Background voices were heard as the caller: test in a quiet room.'],
    'e975a190': ['"Ji, aage boliye" looped: never repeat the same line.', 'Talked over the caller inside a number: wait for the full number.', 'Gave her own cable advice: go to the ticket question instead.'],
    '1102be18': ['Counted digits and kept asking: read the number back and let the caller confirm.', 'Switched to English late: one language per reply, switch at once.'],
    'b1c1ab60': ['"I don\'t have feelings" sounded robotic: answer small talk warmly, like a person.'],
    'f63a7686': ['A long reply was split by the voice engine and sounded broken: keep replies short (voice buffer 150 → 250).', 'Read out data balance after verification: never read data, plan or date unless data is used up.', 'Said "digits don\'t match" after only 2 digits, without checking: wait for all 4 and let the tool decide.'],
    '047cf22e': ['Single words cut her off and she restarted: needs 3 words to interrupt.', 'Answered noise with "didn\'t understand": repeat the question briefly instead.', 'Number came in odd pieces: collect it as 5 + 5.'],
}

def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': 'Bearer ' + KEY})))

def mask(t):
    def num(m):
        d = re.sub(r'\D', '', m.group(0))
        if len(d) == 4 and d not in TEST_LAST4 and not d.startswith('91'):
            return '[hidden]'
        return m.group(0) if d.startswith('91000') or len(d) < 6 else '[caller\'s own number hidden]'
    return re.sub(r'\d(?:[\d ,.]*\d)?', num, t)

calls = [e for e in get(f'https://api.bolna.ai/v2/agent/{AGENT}/executions?page_size=100')['data']
         if (e.get('conversation_duration') or 0) > 0]
calls.sort(key=lambda e: e['created_at'])
out = []
for n, e in enumerate(calls, 1):
    d = get(f"https://api.bolna.ai/executions/{e['id']}/debug")
    turns = []
    for t in (d.get('progression') or {}).get('transcript', []):
        if t.get('kind') == 'message':
            turns.append({'who': 'caller' if t['role'] == 'user' else 'aisha', 'text': mask(roman(t['text'])),
                          'dropped': bool(t.get('not_sent_to_agent'))})
        elif t.get('kind') == 'function_call':
            turns.append({'who': 'tool', 'text': t['tool_name'].replace('custom_task_', '').replace('_', ' ')})
        elif t.get('label'):
            turns.append({'who': 'event', 'text': t['label']})
    when = datetime.fromisoformat(e['created_at']) + timedelta(hours=5, minutes=30)
    out.append({'n': n, 'id': e['id'][:8], 'when': when.strftime('%d %b, %H:%M IST'),
                'seconds': round(e['conversation_duration']), 'turns': turns,
                'lessons': LESSONS.get(e['id'][:8], [])})
(ROOT / 'docs' / 'transcripts.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(out), 'calls exported')

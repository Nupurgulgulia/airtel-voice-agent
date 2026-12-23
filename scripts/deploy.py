"""Create or update the Airtel Bolna agent from agent/config.json, agent/prompt.md and agent/tools/*.json.

Standard library only. Reads secrets from .env and replaces ${NAME} placeholders.
Usage:  python scripts/deploy.py            (create, or update if .agent_id exists)
        python scripts/deploy.py --dry-run  (print the request body with secrets masked)
"""
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
AGENT = ROOT / "agent"
ID_FILE = ROOT / ".agent_id"
API = "https://api.bolna.ai"


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip().upper()] = v.strip().strip('"').strip("'")
    return env


def fill(text, env):
    def sub(m):
        name = m.group(1)
        if not env.get(name):
            raise SystemExit(f"Missing value for {name} in .env")
        return env[name]
    return re.sub(r"\$\{([A-Z0-9_]+)\}", sub, text)


def build(env):
    cfg = json.loads((AGENT / "config.json").read_text(encoding="utf-8"))
    cfg["agent_prompts"]["task_1"]["system_prompt"] = (AGENT / "prompt.md").read_text(encoding="utf-8")
    tools, params = [], {}
    for f in sorted((AGENT / "tools").glob("*.json")):
        raw = f.read_text(encoding="utf-8")
        if "${TRANSFER_NUMBER}" in raw and not env.get("TRANSFER_NUMBER"):
            print(f"Skipping {f.name}: TRANSFER_NUMBER is empty in .env")
            continue
        t = json.loads(fill(raw, env))
        value = t.pop("value")
        # Bolna reads the spoken "one moment" line from tools_params, not from tools[]
        if t.get("pre_call_message"):
            value["pre_call_message"] = t["pre_call_message"]
        tools.append(t)
        params[t["name"]] = value
    cfg["agent_config"]["tasks"][0]["tools_config"]["api_tools"] = {"tools": tools, "tools_params": params}
    return cfg


def call(method, path, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")


def main():
    global ID_FILE
    env = load_env()
    # Test copies: --copy NAME uses its own id file and agent name, never the live agent.
    # --set KEY=VALUE overrides a .env value for this run only (e.g. a wrong MESA_API_KEY).
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--set":
            k, v = args[i + 1].split("=", 1)
            env[k.upper()] = v
    copy_name = args[args.index("--copy") + 1] if "--copy" in args else None
    if copy_name:
        ID_FILE = ROOT / f".agent_id_{copy_name}"
    key = env.get("BOLNA_API_KEY")
    if not key:
        raise SystemExit("BOLNA_API_KEY missing in .env")
    body = build(env)
    if copy_name:
        body["agent_config"]["agent_name"] += f" [TEST COPY: {copy_name}]"
    if "--dry-run" in sys.argv:
        text = json.dumps(body, indent=2)
        for v in (key, env.get("TRANSFER_NUMBER")):
            if v:
                text = text.replace(v, "***")
        print(text)
        return
    if ID_FILE.exists():
        agent_id = ID_FILE.read_text().strip()
        status, resp = call("PUT", f"/v2/agent/{agent_id}", key, body)
    else:
        status, resp = call("POST", "/v2/agent", key, body)
        if status in (200, 201) and isinstance(resp, dict) and resp.get("agent_id"):
            ID_FILE.write_text(resp["agent_id"])
    print(status, resp)
    if status not in (200, 201):
        sys.exit(1)


if __name__ == "__main__":
    main()

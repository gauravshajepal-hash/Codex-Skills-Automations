# Desloppify Backend

`slop-killer` uses `desloppify` as its default code-quality backend on Windows.

Upstream install guidance requires Python 3.11+, but `slop-killer` should not depend on the repo's own interpreter.

Use:

```powershell
python "C:\Users\gaura\.codex\skills\slop-killer\scripts\run_desloppify.py" --print-json
```

Behavior:

- if a compatible Python 3.11+ interpreter already exists, it uses that to create an isolated tool environment
- if the current Python is older, it will try the `py` launcher for a compatible interpreter
- if no compatible interpreter is already installed, it will fall back to `uv` and provision a managed Python
- the installed tool lives under `$CODEX_HOME/tools/desloppify` rather than the repo itself

Common usage:

```powershell
python "C:\Users\gaura\.codex\skills\slop-killer\scripts\run_desloppify.py" --ensure-gitignore . scan --path .
python "C:\Users\gaura\.codex\skills\slop-killer\scripts\run_desloppify.py" next --path .
```

Rules:

- add `.desloppify/` to `.gitignore`
- use `scan` to refresh the living backlog
- use `next` as the execution queue
- resolve the queued work, then rerun `next`
- after that, return to the production gate and validation flow before pushing

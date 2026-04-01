import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


MIN_VERSION = (3, 11)
PREFERRED_MINORS = (12, 11, 13, 14)


def run(command, check=False):
    return subprocess.run(command, capture_output=True, text=True, check=check)


def codex_home():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")


def tool_root():
    return codex_home() / "tools" / "desloppify"


def venv_python_path(venv_dir):
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def venv_desloppify_path(venv_dir):
    if os.name == "nt":
        exe = venv_dir / "Scripts" / "desloppify.exe"
        if exe.exists():
            return exe
        return venv_dir / "Scripts" / "desloppify"
    return venv_dir / "bin" / "desloppify"


def parse_version(text):
    match = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    if not match:
        return None
    major = int(match.group(1))
    minor = int(match.group(2))
    patch = int(match.group(3) or 0)
    return (major, minor, patch)


def is_compatible(version_tuple):
    return version_tuple is not None and version_tuple[:2] >= MIN_VERSION


def version_rank(version_tuple):
    major, minor, patch = version_tuple
    try:
        preference = PREFERRED_MINORS.index(minor)
    except ValueError:
        preference = len(PREFERRED_MINORS)
    return (major == 3, -preference, major, minor, patch)


def current_python_candidate():
    version_tuple = sys.version_info[:3]
    if not is_compatible(version_tuple):
        return None
    return {
        "source": "current",
        "python": sys.executable,
        "version": list(version_tuple),
    }


def py_launcher_candidates():
    py = shutil.which("py")
    if not py:
        return []

    result = run([py, "-0p"])
    if result.returncode != 0:
        return []

    candidates = []
    for raw_line in result.stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = re.search(r"(?P<version>\d+\.\d+(?:\.\d+)?)", line)
        path_match = re.search(r"([A-Za-z]:\\.*)$", line)
        if not match or not path_match:
            continue
        version_tuple = parse_version(match.group("version"))
        path = path_match.group(1).strip()
        if not is_compatible(version_tuple):
            continue
        candidates.append(
            {
                "source": "py-launcher",
                "python": path,
                "version": list(version_tuple),
            }
        )

    candidates.sort(key=lambda item: version_rank(tuple(item["version"])), reverse=True)
    return candidates


def choose_python_candidate():
    candidates = []
    current = current_python_candidate()
    if current:
        candidates.append(current)
    candidates.extend(py_launcher_candidates())

    seen = set()
    deduped = []
    for candidate in candidates:
        key = candidate["python"]
        if key in seen:
            continue
        seen.add(key)
        deduped.append(candidate)
    if deduped:
        deduped.sort(key=lambda item: version_rank(tuple(item["version"])), reverse=True)
        return deduped[0]
    return None


def ensure_with_uv(venv_dir):
    uv = shutil.which("uv")
    if not uv:
        raise RuntimeError(
            "No Python 3.11+ interpreter was found and uv is unavailable, so desloppify cannot be provisioned."
        )

    preferred_specs = ["3.12", "3.11", "3.13", "3.14"]
    errors = []
    for spec in preferred_specs:
        create = run([uv, "venv", "--clear", "--python", spec, str(venv_dir)])
        if create.returncode != 0:
            errors.append({"python": spec, "stderr": create.stderr.strip()})
            continue
        py_path = str(venv_python_path(venv_dir))
        install = run([uv, "pip", "install", "--python", py_path, "--upgrade", "desloppify[full]"])
        if install.returncode == 0:
            return {
                "source": "uv-managed",
                "python": spec,
                "version": [int(part) for part in spec.split(".")] + [0],
                "venv_python": py_path,
                "desloppify": str(venv_desloppify_path(venv_dir)),
            }
        errors.append({"python": spec, "stderr": install.stderr.strip()})

    raise RuntimeError("Failed to provision desloppify with uv: " + json.dumps(errors))


def ensure_desloppify(upgrade=False):
    root = tool_root()
    venv_dir = root / "venv"
    root.mkdir(parents=True, exist_ok=True)
    meta_path = root / "install.json"
    exe_path = venv_desloppify_path(venv_dir)
    py_path = venv_python_path(venv_dir)

    if not upgrade and exe_path.exists() and py_path.exists():
        probe = run([str(exe_path), "--version"])
        if probe.returncode == 0:
            info = {
                "source": "existing-venv",
                "python": str(py_path),
                "venv_python": str(py_path),
                "desloppify": str(exe_path),
                "version_output": probe.stdout.strip() or probe.stderr.strip(),
            }
            meta_path.write_text(json.dumps(info, indent=2), encoding="utf-8")
            return info

    candidate = choose_python_candidate()
    uv = shutil.which("uv")

    if candidate and uv:
        create = run([uv, "venv", "--clear", "--python", candidate["python"], str(venv_dir)])
        if create.returncode == 0:
            install = run(
                [uv, "pip", "install", "--python", str(py_path), "--upgrade", "desloppify[full]"]
            )
            if install.returncode == 0:
                exe_path = venv_desloppify_path(venv_dir)
                info = dict(candidate)
                info.update(
                    {
                        "venv_python": str(py_path),
                        "desloppify": str(exe_path),
                    }
                )
                meta_path.write_text(json.dumps(info, indent=2), encoding="utf-8")
                return info

    if candidate and not uv:
        create = run([candidate["python"], "-m", "venv", str(venv_dir)])
        if create.returncode == 0:
            install = run([str(py_path), "-m", "pip", "install", "--upgrade", "desloppify[full]"])
            if install.returncode == 0:
                exe_path = venv_desloppify_path(venv_dir)
                info = dict(candidate)
                info.update(
                    {
                        "venv_python": str(py_path),
                        "desloppify": str(exe_path),
                    }
                )
                meta_path.write_text(json.dumps(info, indent=2), encoding="utf-8")
                return info

    info = ensure_with_uv(venv_dir)
    meta_path.write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


def ensure_gitignore(repo_root):
    repo = Path(repo_root).resolve()
    gitignore = repo / ".gitignore"
    marker = ".desloppify/"

    if gitignore.exists():
        existing = gitignore.read_text(encoding="utf-8", errors="ignore").splitlines()
    else:
        existing = []

    normalized = {line.strip() for line in existing}
    if marker in normalized or ".desloppify" in normalized:
        return False

    new_lines = list(existing)
    if new_lines and new_lines[-1].strip():
        new_lines.append("")
    new_lines.append(marker)
    gitignore.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Install desloppify into an isolated Codex-managed environment and optionally run it."
    )
    parser.add_argument("--upgrade", action="store_true", help="Force reinstall or upgrade of desloppify.")
    parser.add_argument(
        "--ensure-gitignore",
        metavar="REPO",
        help="Ensure .desloppify/ is present in the target repo's .gitignore before running commands.",
    )
    parser.add_argument(
        "--update-codex-skill",
        action="store_true",
        help="Run `desloppify update-skill codex` after ensuring the tool is installed.",
    )
    parser.add_argument(
        "--print-json",
        action="store_true",
        help="Print installation metadata as JSON when no desloppify command is supplied.",
    )
    parser.add_argument("desloppify_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()

    info = ensure_desloppify(upgrade=args.upgrade)
    exe = info["desloppify"]

    if args.ensure_gitignore:
        ensure_gitignore(args.ensure_gitignore)

    if args.update_codex_skill:
        update = run([exe, "update-skill", "codex"])
        if update.returncode != 0:
            sys.stderr.write(update.stderr)
            return update.returncode
        if update.stdout:
            sys.stdout.write(update.stdout)

    forward_args = list(args.desloppify_args)
    if forward_args and forward_args[0] == "--":
        forward_args = forward_args[1:]

    if forward_args:
        result = subprocess.run([exe] + forward_args)
        return result.returncode

    if args.print_json or not forward_args:
        sys.stdout.write(json.dumps(info, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

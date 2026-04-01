#!/usr/bin/env bash
set -euo pipefail

log() {
  printf '[airlock-prod] %s\n' "$*"
}

have() {
  command -v "$1" >/dev/null 2>&1
}

file_has_script() {
  local script_name="$1"
  grep -Eq "\"${script_name}\"[[:space:]]*:" package.json
}

pick_node_runner() {
  if [[ -f pnpm-lock.yaml ]] && have pnpm; then
    echo "pnpm"
    return
  fi
  if [[ -f yarn.lock ]] && have yarn; then
    echo "yarn"
    return
  fi
  if [[ -f bun.lockb || -f bun.lock ]] && have bun; then
    echo "bun"
    return
  fi
  if have npm; then
    echo "npm"
    return
  fi
  echo ""
}

run_node_script() {
  local runner="$1"
  local script_name="$2"
  case "$runner" in
    pnpm) pnpm "$script_name" ;;
    yarn) yarn "$script_name" ;;
    bun) bun run "$script_name" ;;
    npm) npm run "$script_name" ;;
    *) return 1 ;;
  esac
}

run_if_make_target() {
  local target="$1"
  if [[ -f Makefile ]] && grep -Eq "^${target}:" Makefile && have make; then
    log "Running make ${target}"
    make "$target"
    return 0
  fi
  return 1
}

ran_any=0

if [[ -f package.json ]]; then
  runner="$(pick_node_runner)"
  if [[ -n "$runner" ]]; then
    for script_name in lint typecheck test build; do
      if file_has_script "$script_name"; then
        log "Running ${runner} ${script_name}"
        run_node_script "$runner" "$script_name"
        ran_any=1
      fi
    done
  fi
fi

if [[ -f pyproject.toml || -f requirements.txt || -f setup.py ]]; then
  if have ruff; then
    log "Running ruff check ."
    ruff check .
    ran_any=1
  fi
  if have pytest && { [[ -d tests ]] || [[ -f pytest.ini ]] || grep -Eq 'pytest' pyproject.toml 2>/dev/null; }; then
    log "Running pytest -q"
    pytest -q
    ran_any=1
  elif have python && [[ -d tests ]]; then
    log "Running python -m pytest -q"
    python -m pytest -q
    ran_any=1
  fi
  if have mypy && { [[ -f mypy.ini ]] || [[ -f pyproject.toml ]]; }; then
    log "Running mypy ."
    mypy .
    ran_any=1
  fi
fi

if [[ -f Cargo.toml ]] && have cargo; then
  log "Running cargo test --all-targets --all-features"
  cargo test --all-targets --all-features
  ran_any=1
  if have cargo-clippy || cargo clippy -V >/dev/null 2>&1; then
    log "Running cargo clippy --all-targets --all-features -- -D warnings"
    cargo clippy --all-targets --all-features -- -D warnings
    ran_any=1
  fi
fi

if [[ -f go.mod ]] && have go; then
  log "Running go test ./..."
  go test ./...
  ran_any=1
fi

if compgen -G "*.sln" >/dev/null || compgen -G "*.csproj" >/dev/null; then
  if have dotnet; then
    log "Running dotnet test"
    dotnet test
    ran_any=1
  fi
fi

if [[ -f pom.xml ]] && have mvn; then
  log "Running mvn -B test"
  mvn -B test
  ran_any=1
fi

if [[ -f build.gradle || -f build.gradle.kts || -f gradlew ]]; then
  if [[ -x ./gradlew ]]; then
    log "Running ./gradlew test"
    ./gradlew test
    ran_any=1
  elif have gradle; then
    log "Running gradle test"
    gradle test
    ran_any=1
  fi
fi

run_if_make_target "check" && ran_any=1 || true
run_if_make_target "test" && ran_any=1 || true
run_if_make_target "lint" && ran_any=1 || true

if [[ "$ran_any" -eq 0 ]]; then
  log "No generic production checks detected. Add repo-specific commands to .airlock/scripts/run-prod-gates.sh if needed."
fi

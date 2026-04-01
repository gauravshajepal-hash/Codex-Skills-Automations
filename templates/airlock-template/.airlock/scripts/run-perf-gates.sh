#!/usr/bin/env bash
set -euo pipefail

log() {
  printf '[airlock-perf] %s\n' "$*"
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
    for script_name in benchmark bench perf; do
      if file_has_script "$script_name"; then
        log "Running ${runner} ${script_name}"
        run_node_script "$runner" "$script_name"
        ran_any=1
      fi
    done
  fi
fi

if [[ -f Cargo.toml ]] && have cargo && [[ -d benches ]]; then
  log "Running cargo bench"
  cargo bench
  ran_any=1
fi

if [[ -f go.mod ]] && have go; then
  if grep -R "func Benchmark" . --include='*_test.go' >/dev/null 2>&1; then
    log "Running go test ./... -run=^$ -bench=."
    go test ./... -run=^$ -bench=.
    ran_any=1
  fi
fi

if [[ -f pyproject.toml || -f requirements.txt || -f setup.py ]]; then
  if have pytest; then
    if [[ -d benchmarks ]]; then
      log "Running pytest benchmarks -q"
      pytest benchmarks -q
      ran_any=1
    elif [[ -d tests/benchmarks ]]; then
      log "Running pytest tests/benchmarks -q"
      pytest tests/benchmarks -q
      ran_any=1
    fi
  fi
fi

run_if_make_target "benchmark" && ran_any=1 || true
run_if_make_target "bench" && ran_any=1 || true
run_if_make_target "perf" && ran_any=1 || true

if [[ "$ran_any" -eq 0 ]]; then
  log "No benchmark or performance command detected. Skipping perf gate."
fi

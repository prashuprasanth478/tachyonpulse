#!/usr/bin/env bash
# Allow a profiler to attach to a running Python process (development only).
set -euo pipefail

case "$(uname -s)" in
  Linux)
    scope=/proc/sys/kernel/yama/ptrace_scope
    if [[ -f "$scope" ]]; then
      echo "Current ptrace_scope: $(cat "$scope")"
      # 0 lets any process of the same user attach. Resets on reboot.
      echo 0 | sudo tee "$scope" >/dev/null
      echo "New ptrace_scope: $(cat "$scope")"
    else
      echo "Yama is not enabled; no change needed."
    fi
    ;;
  Darwin)
    echo "macOS: run the profiler with sudo."
    ;;
  *)
    echo "Windows: run the terminal as Administrator if attaching is denied."
    ;;
esac

#!/usr/bin/env bash
set -u
printf '\n=== CommerceIQ | Mac environment audit (read-only) ===\n'
printf 'CPU architecture: '; uname -m
printf 'macOS: '; sw_vers -productVersion
printf 'Shell: '; printf '%s\n' "$SHELL"
for cmd in xcode-select brew python3 git code psql java; do
  printf '\n[%s]\n' "$cmd"
  if command -v "$cmd" >/dev/null 2>&1; then
    case "$cmd" in
      xcode-select) xcode-select -p 2>&1 || true ;;
      brew) brew --version | head -n 1 ;;
      python3) python3 --version ;;
      git) git --version ;;
      code) code --version | head -n 1 ;;
      psql) psql --version ;;
      java) java -version 2>&1 | head -n 1 ;;
    esac
  else
    printf 'not found in PATH\n'
  fi
done
printf '\nDisk free space on home volume:\n'
df -h "$HOME" | tail -n 1
printf '\nNo installations or system changes were performed.\n'

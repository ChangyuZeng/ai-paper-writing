#!/usr/bin/env bash
# Multi-agent installer for the ai-paper-writing skill (v0.2.0).
# Installs only the ai-paper-writing/ skill directory with safe overwrite
# protection and post-install SHA-256 verification.

set -euo pipefail

SKILL_NAME="ai-paper-writing"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="${SCRIPT_DIR}/${SKILL_NAME}"

WANT_CODEX=0
WANT_CLAUDE=0
WANT_AGENTS=0
WANT_KIMI=0
WANT_ALL=0
PROJECT_MODE=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [TARGETS...] [OPTIONS]

Install the ai-paper-writing/ skill directory for one or more AI coding agents.
By default, refuses to overwrite an existing destination (including symlinks).

Targets:
  --codex     Install to ${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing
              (or ./.codex/skills/ai-paper-writing with --project)
  --claude    Install to $HOME/.claude/skills/ai-paper-writing
              (or ./.claude/skills/ai-paper-writing with --project)
  --agents    Install to $HOME/.agents/skills/ai-paper-writing
              (or ./.agents/skills/ai-paper-writing with --project)
  --kimi      Install to $HOME/.kimi-code/skills/ai-paper-writing
              (uses $HOME/.kimi/skills/ai-paper-writing if $HOME/.kimi/skills
               already exists and $HOME/.kimi-code does not;
               or ./.kimi-code/skills/ai-paper-writing with --project)
  --all       Install to all four targets above

Options:
  --project   Install into project-local skill directories under the current
              working directory (defaults to ./.claude/skills and ./.agents/skills
              when no specific target flags are given)
  --force     Replace an existing destination path (file, directory, or symlink)
  -h, --help  Show this help message and exit

Examples:
  ./install.sh --codex
  ./install.sh --claude --agents
  ./install.sh --all
  ./install.sh --project
  ./install.sh --codex --force
EOF
}

sha256_file() {
  local file="$1"
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$file" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$file" | awk '{print $1}'
  else
    python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$file"
  fi
}

list_rel_files() {
  local root="$1"
  (
    cd "$root"
    find . -type f \
      ! -path '*/__pycache__/*' \
      ! -name '*.pyc' \
      ! -name '.DS_Store' \
      | sed 's|^\./||' \
      | LC_ALL=C sort
  )
}

verify_install() {
  local src="$1"
  local dst="$2"
  local src_list dst_list
  src_list="$(list_rel_files "$src")"
  dst_list="$(list_rel_files "$dst")"

  if [ "$src_list" != "$dst_list" ]; then
    echo "Error: Installed file list mismatch at ${dst}." >&2
    return 1
  fi

  local count=0
  local rel src_hash dst_hash
  while IFS= read -r rel; do
    [ -z "$rel" ] && continue
    src_hash="$(sha256_file "${src}/${rel}")"
    dst_hash="$(sha256_file "${dst}/${rel}")"
    if [ "$src_hash" != "$dst_hash" ]; then
      echo "Error: SHA-256 mismatch for ${rel} at ${dst}." >&2
      return 1
    fi
    count=$((count + 1))
  done <<EOF
${src_list}
EOF

  echo "  Verified ${count} files (SHA-256 match)."
  return 0
}

install_one() {
  local dest="$1"
  local parent
  parent="$(dirname "$dest")"

  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$FORCE" -ne 1 ]; then
      echo "Error: Destination already exists: ${dest}" >&2
      echo "       Refusing to overwrite without --force." >&2
      return 1
    fi
    # Safety guard before rm -rf
    case "$dest" in
      */"${SKILL_NAME}")
        rm -rf "$dest"
        ;;
      *)
        echo "Error: Refusing to remove unexpected destination path: ${dest}" >&2
        return 1
        ;;
    esac
  fi

  mkdir -p "$parent"
  mkdir -p "$dest"

  local rel dir
  while IFS= read -r rel; do
    [ -z "$rel" ] && continue
    dir="$(dirname "${dest}/${rel}")"
    mkdir -p "$dir"
    cp -p "${SRC_DIR}/${rel}" "${dest}/${rel}"
  done <<EOF
$(list_rel_files "$SRC_DIR")
EOF

  echo "Installed ${SKILL_NAME} -> ${dest}"
  verify_install "$SRC_DIR" "$dest"
}

if [ $# -eq 0 ]; then
  usage >&2
  exit 2
fi

while [ $# -gt 0 ]; do
  case "$1" in
    --codex)
      WANT_CODEX=1
      ;;
    --claude)
      WANT_CLAUDE=1
      ;;
    --agents)
      WANT_AGENTS=1
      ;;
    --kimi)
      WANT_KIMI=1
      ;;
    --all)
      WANT_ALL=1
      ;;
    --project)
      PROJECT_MODE=1
      ;;
    --force)
      FORCE=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: Unknown option: $1" >&2
      echo "Run './install.sh --help' for usage." >&2
      exit 2
      ;;
  esac
  shift
done

if [ ! -d "$SRC_DIR" ] || [ ! -f "${SRC_DIR}/SKILL.md" ]; then
  echo "Error: Source skill directory not found at ${SRC_DIR}" >&2
  exit 1
fi

if [ "$WANT_ALL" -eq 1 ]; then
  WANT_CODEX=1
  WANT_CLAUDE=1
  WANT_AGENTS=1
  WANT_KIMI=1
fi

if [ "$PROJECT_MODE" -eq 1 ] && [ "$WANT_CODEX" -eq 0 ] && [ "$WANT_CLAUDE" -eq 0 ] && [ "$WANT_AGENTS" -eq 0 ] && [ "$WANT_KIMI" -eq 0 ]; then
  WANT_CLAUDE=1
  WANT_AGENTS=1
fi

if [ "$WANT_CODEX" -eq 0 ] && [ "$WANT_CLAUDE" -eq 0 ] && [ "$WANT_AGENTS" -eq 0 ] && [ "$WANT_KIMI" -eq 0 ]; then
  echo "Error: No installation target selected." >&2
  usage >&2
  exit 2
fi

TARGETS=()
add_target() {
  local candidate="$1"
  local existing
  for existing in "${TARGETS[@]+"${TARGETS[@]}"}"; do
    if [ "$existing" = "$candidate" ]; then
      return 0
    fi
  done
  TARGETS+=("$candidate")
}

if [ "$PROJECT_MODE" -eq 1 ]; then
  BASE_DIR="$(pwd)"
  [ "$WANT_CODEX" -eq 1 ]  && add_target "${BASE_DIR}/.codex/skills/${SKILL_NAME}"
  [ "$WANT_CLAUDE" -eq 1 ] && add_target "${BASE_DIR}/.claude/skills/${SKILL_NAME}"
  [ "$WANT_AGENTS" -eq 1 ] && add_target "${BASE_DIR}/.agents/skills/${SKILL_NAME}"
  [ "$WANT_KIMI" -eq 1 ]   && add_target "${BASE_DIR}/.kimi-code/skills/${SKILL_NAME}"
else
  if [ "$WANT_CODEX" -eq 1 ]; then
    CODEX_BASE="${CODEX_HOME:-${HOME}/.codex}"
    add_target "${CODEX_BASE}/skills/${SKILL_NAME}"
  fi
  if [ "$WANT_CLAUDE" -eq 1 ]; then
    add_target "${HOME}/.claude/skills/${SKILL_NAME}"
  fi
  if [ "$WANT_AGENTS" -eq 1 ]; then
    add_target "${HOME}/.agents/skills/${SKILL_NAME}"
  fi
  if [ "$WANT_KIMI" -eq 1 ]; then
    if [ -d "${HOME}/.kimi/skills" ] && [ ! -e "${HOME}/.kimi-code" ]; then
      echo "Note: Found existing ${HOME}/.kimi/skills (and no ~/.kimi-code); targeting legacy Kimi path."
      add_target "${HOME}/.kimi/skills/${SKILL_NAME}"
    else
      add_target "${HOME}/.kimi-code/skills/${SKILL_NAME}"
    fi
  fi
fi

# Atomic pre-flight check when --force is not enabled
if [ "$FORCE" -ne 1 ]; then
  CONFLICTS=()
  for dest in "${TARGETS[@]}"; do
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      CONFLICTS+=("$dest")
    fi
  done
  if [ "${#CONFLICTS[@]}" -gt 0 ]; then
    echo "Error: Refusing to overwrite existing destination(s) without --force:" >&2
    for dest in "${CONFLICTS[@]}"; do
      echo "  - ${dest}" >&2
    done
    echo "Re-run with --force to replace existing installation(s)." >&2
    exit 1
  fi
fi

for dest in "${TARGETS[@]}"; do
  install_one "$dest"
done

echo "Done."

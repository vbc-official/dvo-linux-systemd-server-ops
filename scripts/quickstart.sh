#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="132"
SKILL_SLUG="dvo-linux-systemd-server-ops"
REPO_URL="https://github.com/vbc-official/dvo-linux-systemd-server-ops.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "OS Distribution & Init" "Linux distro and version (e.g., Ubuntu 24.04 LTS, Debian 12, Rocky 9)."
  printf '  - %s: %s\n' "Service Binary & User" "Executable path, working directory, dedicated system user, and environment file path."
  printf '  - %s: %s\n' "Resource & Port Profile" "Expected file descriptors (LimitNOFILE), memory ceiling, and listening ports."
  printf '  - %s: %s\n' "Log Retention Policy" "Max disk quota for journald and rotation frequency/compression for file logs."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Verified /etc/systemd/system/<service>.service unit with sandboxing and restart policy"
  printf '%s\n' "2. [ ] Bounded journald.conf and /etc/logrotate.d/<service> configuration"
  printf '%s\n' "3. [ ] Sysctl tuning file in /etc/sysctl.d/ and active firewall rules"
  printf '%s\n' "4. [ ] Tested crash-recovery and boot-persistence verification"
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac

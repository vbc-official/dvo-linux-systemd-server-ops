#!/usr/bin/env python3
"""Python runner and input validator for dvo-linux-systemd-server-ops."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "132",
  "slug": "dvo-linux-systemd-server-ops",
  "title": "Linux Server Administration, Systemd Services, and Log Rotation",
  "description": "Configures hardened systemd service units, journald/logrotate policies, sysctl kernel tuning, and safe SSH/firewall baselines for production Linux hosts.",
  "category": "Cloud, DevOps & Platform",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "OS Distribution & Init",
      "detail": "Linux distro and version (e.g., Ubuntu 24.04 LTS, Debian 12, Rocky 9)."
    },
    {
      "field": "Service Binary & User",
      "detail": "Executable path, working directory, dedicated system user, and environment file path."
    },
    {
      "field": "Resource & Port Profile",
      "detail": "Expected file descriptors (LimitNOFILE), memory ceiling, and listening ports."
    },
    {
      "field": "Log Retention Policy",
      "detail": "Max disk quota for journald and rotation frequency/compression for file logs."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Author Hardened Systemd Unit File",
      "actions": [
        "Create /etc/systemd/system/<service>.service with Type=simple or notify, User/Group, WorkingDirectory, and EnvironmentFile.",
        "Add Restart=on-failure, RestartSec=5s, LimitNOFILE=65536, and sandboxing (NoNewPrivileges=true, ProtectSystem=strict, PrivateTmp=true)."
      ]
    },
    {
      "stepTitle": "Configure Journald and Logrotate Bounds",
      "actions": [
        "Set SystemMaxUse=500M and MaxRetentionSec=14day in /etc/systemd/journald.conf and restart systemd-journald.",
        "Add /etc/logrotate.d/<service> with daily rotation, rotate 14, compress, delaycompress, and copytruncate or postrotate reload."
      ]
    },
    {
      "stepTitle": "Apply Kernel and Network Sysctl Tuning",
      "actions": [
        "Create /etc/sysctl.d/99-production.conf for somaxconn, file-max, tcp_tw_reuse, and swappiness tuning.",
        "Apply with sysctl --system and verify effective limits."
      ]
    },
    {
      "stepTitle": "Verify Firewall and Security Updates",
      "actions": [
        "Configure ufw or nftables to allow only required ingress ports (22/SSH, 80, 443) and drop everything else.",
        "Enable unattended-upgrades (or dnf-automatic) for security patches."
      ]
    },
    {
      "stepTitle": "Validate Reload, Restart, and Boot Persistence",
      "actions": [
        "Run systemd-analyze verify /etc/systemd/system/<service>.service and systemctl daemon-reload.",
        "Enable and start the service, then test kill -9 recovery and logrotate --debug."
      ]
    }
  ],
  "rules": [
    "Always run systemd-analyze verify before reloading systemd in production.",
    "Set MemoryMax and TasksMax on non-critical sidecars so a runaway process cannot OOM-kill the primary database or SSHD.",
    "Keep at least 15-20% free disk buffer on / and /var to prevent filesystem corruption and journald lockups."
  ],
  "pitfalls": [
    "Forgetting systemctl daemon-reload after editing a unit file, causing old parameters to persist.",
    "Setting ProtectSystem=strict without ReadWritePaths= for the app's data/log directory, causing startup failure.",
    "Using logrotate without postrotate signal or copytruncate, causing apps to keep writing to deleted unlinked file descriptors."
  ],
  "checklist": [
    "Verified /etc/systemd/system/<service>.service unit with sandboxing and restart policy",
    "Bounded journald.conf and /etc/logrotate.d/<service> configuration",
    "Sysctl tuning file in /etc/sysctl.d/ and active firewall rules",
    "Tested crash-recovery and boot-persistence verification"
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };

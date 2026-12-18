# Linux Server Administration, Systemd Services, and Log Rotation (Quản trị máy chủ Linux, Systemd Service và xoay vòng Log)

> **Category / Danh mục:** Cloud, DevOps & Platform | **Repository:** `vbc-official/dvo-linux-systemd-server-ops` | **License:** MIT

- **EN:** Configures hardened systemd service units, journald/logrotate policies, sysctl kernel tuning, and safe SSH/firewall baselines for production Linux hosts.
- **VI:** **Quản trị máy chủ Linux, Systemd Service và xoay vòng Log** - Cấu hình systemd service unit tăng cường bảo mật, chính sách journald/logrotate, tinh chỉnh nhân sysctl và chuẩn hóa SSH cùng tường lửa cho máy chủ Linux production.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Linux Server Administration, Systemd Services, and Log Rotation** (**Quản trị máy chủ Linux, Systemd Service và xoay vòng Log**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Deploying services on bare-metal or VM Linux hosts (Ubuntu, Debian, RHEL/Rocky) without container orchestration.
- Services crash silently without automatic restart, exhaust open file descriptors, or fill /var/log.
- Hardening a newly provisioned VPS or server before exposing it to production traffic.

**Sample Prompts (EN / VI):**
- *"Use `dvo-linux-systemd-server-ops` to execute Linux Server Administration, Systemd Services, and Log Rotation for my current project."*
- *"Áp dụng skill `dvo-linux-systemd-server-ops` (Quản trị máy chủ Linux, Systemd Service và xoay vòng Log) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Linux Server Administration, Systemd Services, and Log Rotation."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Manage every long-running daemon as a systemd unit with explicit Restart policies, resource limits, and sandboxing directives.
- Enforce strict disk bounds on both systemd-journald and application logrotate configs so logs never fill the root filesystem.
- Apply defense-in-depth at the host level: minimal open ports, key-only SSH, automatic security updates, and tuned sysctl.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **OS Distribution & Init** | Linux distro and version (e.g., Ubuntu 24.04 LTS, Debian 12, Rocky 9). |
| **Service Binary & User** | Executable path, working directory, dedicated system user, and environment file path. |
| **Resource & Port Profile** | Expected file descriptors (LimitNOFILE), memory ceiling, and listening ports. |
| **Log Retention Policy** | Max disk quota for journald and rotation frequency/compression for file logs. |

**Sample JSON Payload (`input.json`):**
```json
{
  "OS Distribution & Init": "<Linux distro and version (e.g., Ubuntu 24.04 LTS>",
  "Service Binary & User": "<Executable path, working directory, dedicated sy>",
  "Resource & Port Profile": "<Expected file descriptors (LimitNOFILE), memory >",
  "Log Retention Policy": "<Max disk quota for journald and rotation frequen>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Author Hardened Systemd Unit File
  - Create /etc/systemd/system/<service>.service with Type=simple or notify, User/Group, WorkingDirectory, and EnvironmentFile.
  - Add Restart=on-failure, RestartSec=5s, LimitNOFILE=65536, and sandboxing (NoNewPrivileges=true, ProtectSystem=strict, PrivateTmp=true).

### Step 2: Configure Journald and Logrotate Bounds
  - Set SystemMaxUse=500M and MaxRetentionSec=14day in /etc/systemd/journald.conf and restart systemd-journald.
  - Add /etc/logrotate.d/<service> with daily rotation, rotate 14, compress, delaycompress, and copytruncate or postrotate reload.

### Step 3: Apply Kernel and Network Sysctl Tuning
  - Create /etc/sysctl.d/99-production.conf for somaxconn, file-max, tcp_tw_reuse, and swappiness tuning.
  - Apply with sysctl --system and verify effective limits.

### Step 4: Verify Firewall and Security Updates
  - Configure ufw or nftables to allow only required ingress ports (22/SSH, 80, 443) and drop everything else.
  - Enable unattended-upgrades (or dnf-automatic) for security patches.

### Step 5: Validate Reload, Restart, and Boot Persistence
  - Run systemd-analyze verify /etc/systemd/system/<service>.service and systemctl daemon-reload.
  - Enable and start the service, then test kill -9 recovery and logrotate --debug.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Always run systemd-analyze verify before reloading systemd in production.
- Set MemoryMax and TasksMax on non-critical sidecars so a runaway process cannot OOM-kill the primary database or SSHD.
- Keep at least 15-20% free disk buffer on / and /var to prevent filesystem corruption and journald lockups.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Forgetting systemctl daemon-reload after editing a unit file, causing old parameters to persist.
- [!] Setting ProtectSystem=strict without ReadWritePaths= for the app's data/log directory, causing startup failure.
- [!] Using logrotate without postrotate signal or copytruncate, causing apps to keep writing to deleted unlinked file descriptors.

### Verification Checklist
- [ ] Verified /etc/systemd/system/<service>.service unit with sandboxing and restart policy
- [ ] Bounded journald.conf and /etc/logrotate.d/<service> configuration
- [ ] Sysctl tuning file in /etc/sysctl.d/ and active firewall rules
- [ ] Tested crash-recovery and boot-persistence verification

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dvo-linux-systemd-server-ops.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dvo-linux-systemd-server-ops` (Windows) or `~/.gemini/config/plugins/dvo-linux-systemd-server-ops` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dvo-linux-systemd-server-ops/` into `.agents/skills/dvo-linux-systemd-server-ops` or `.claude/skills/dvo-linux-systemd-server-ops`.

### Repository Layout / Cấu trúc tệp
```text
dvo-linux-systemd-server-ops/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dvo-linux-systemd-server-ops/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).

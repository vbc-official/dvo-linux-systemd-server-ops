---
name: dvo-linux-systemd-server-ops
description: >-
  Use when: Deploying services on bare-metal or VM Linux hosts (Ubuntu, Debian, RHEL/Rocky) without container orchestration. Configures hardened systemd service units, journald/logrotate policies, sysctl kernel tuning, and safe SSH/firewall baselines for production Linux hosts. Produces: Verified /etc/systemd/system/<service>.service unit with sandboxing and restart policy. | Kích hoạt khi cần: Quản trị máy chủ Linux, Systemd Service và xoay vòng Log - Cấu hình systemd service unit tăng cường bảo mật, chính sách journald/logrotate, tinh chỉnh nhân sysctl và chuẩn hóa SSH cùng tường lửa cho máy chủ Linux production..
---

# Linux Server Administration, Systemd Services, and Log Rotation (Quản trị máy chủ Linux, Systemd Service và xoay vòng Log)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Cloud, DevOps & Platform | **Repository:** `vbc-official/dvo-linux-systemd-server-ops`
> **VI Summary:** Cấu hình systemd service unit tăng cường bảo mật, chính sách journald/logrotate, tinh chỉnh nhân sysctl và chuẩn hóa SSH cùng tường lửa cho máy chủ Linux production.

## 1. When to Use / Khi nào kích hoạt
- Deploying services on bare-metal or VM Linux hosts (Ubuntu, Debian, RHEL/Rocky) without container orchestration.
- Services crash silently without automatic restart, exhaust open file descriptors, or fill /var/log.
- Hardening a newly provisioned VPS or server before exposing it to production traffic.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Manage every long-running daemon as a systemd unit with explicit Restart policies, resource limits, and sandboxing directives.
- Enforce strict disk bounds on both systemd-journald and application logrotate configs so logs never fill the root filesystem.
- Apply defense-in-depth at the host level: minimal open ports, key-only SSH, automatic security updates, and tuned sysctl.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **OS Distribution & Init** | Linux distro and version (e.g., Ubuntu 24.04 LTS, Debian 12, Rocky 9). |
| **Service Binary & User** | Executable path, working directory, dedicated system user, and environment file path. |
| **Resource & Port Profile** | Expected file descriptors (LimitNOFILE), memory ceiling, and listening ports. |
| **Log Retention Policy** | Max disk quota for journald and rotation frequency/compression for file logs. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Always run systemd-analyze verify before reloading systemd in production.
- Set MemoryMax and TasksMax on non-critical sidecars so a runaway process cannot OOM-kill the primary database or SSHD.
- Keep at least 15-20% free disk buffer on / and /var to prevent filesystem corruption and journald lockups.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Forgetting systemctl daemon-reload after editing a unit file, causing old parameters to persist.
- [!] Setting ProtectSystem=strict without ReadWritePaths= for the app's data/log directory, causing startup failure.
- [!] Using logrotate without postrotate signal or copytruncate, causing apps to keep writing to deleted unlinked file descriptors.

### Verification Checklist
- [ ] Verified /etc/systemd/system/<service>.service unit with sandboxing and restart policy
- [ ] Bounded journald.conf and /etc/logrotate.d/<service> configuration
- [ ] Sysctl tuning file in /etc/sysctl.d/ and active firewall rules
- [ ] Tested crash-recovery and boot-persistence verification

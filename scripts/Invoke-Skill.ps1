<#
.SYNOPSIS
PowerShell runner for standalone skill repository dvo-linux-systemd-server-ops.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/dvo-linux-systemd-server-ops'
)

$ErrorActionPreference = 'Stop'
$SkillId = '132'
$SkillSlug = 'dvo-linux-systemd-server-ops'
$RepoUrl = 'https://github.com/vbc-official/dvo-linux-systemd-server-ops.git'

$RequiredInputs = @(
    @{ Field = 'OS Distribution & Init'; Detail = 'Linux distro and version (e.g., Ubuntu 24.04 LTS, Debian 12, Rocky 9).' },
    @{ Field = 'Service Binary & User'; Detail = 'Executable path, working directory, dedicated system user, and environment file path.' },
    @{ Field = 'Resource & Port Profile'; Detail = 'Expected file descriptors (LimitNOFILE), memory ceiling, and listening ports.' },
    @{ Field = 'Log Retention Policy'; Detail = 'Max disk quota for journald and rotation frequency/compression for file logs.' }
)
$Checklist = @(
    'Verified /etc/systemd/system/<service>.service unit with sandboxing and restart policy',
    'Bounded journald.conf and /etc/logrotate.d/<service> configuration',
    'Sysctl tuning file in /etc/sysctl.d/ and active firewall rules',
    'Tested crash-recovery and boot-persistence verification'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Linux Server Administration, Systemd Services, and Log Rotation'
            Category = 'Cloud, DevOps & Platform'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}

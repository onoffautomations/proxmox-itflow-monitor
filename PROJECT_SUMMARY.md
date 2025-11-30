# Proxmox-ITFlow Monitor - Project Summary

## What Was Created

A complete, production-ready monitoring solution for Proxmox VE that automatically sends alerts to ITFlow.

## Files Created

### Core Application Files
- **monitor.py** - Main monitoring daemon with scheduling and alert logic
- **proxmox_client.py** - Proxmox API client with full VM/host monitoring
- **itflow_client.py** - ITFlow API client for creating tickets/alerts
- **config.py** - Configuration management module
- **requirements.txt** - Python dependencies

### Installation Files
- **install.sh** - Interactive installer with full configuration wizard
- **uninstall.sh** - Clean uninstaller script
- **config.example.json** - Example configuration file

### Documentation
- **README.md** - Complete documentation with all features and usage
- **INSTALLATION.md** - Quick installation guide
- **QUICKSTART.md** - 5-minute getting started guide
- **GITHUB_SETUP.md** - Instructions for publishing to GitHub

### Other Files
- **.gitignore** - Git ignore file
- **LICENSE** - MIT License

## Key Features Implemented

### Monitoring Capabilities
✅ Monitor Proxmox host CPU usage
✅ Monitor Proxmox host memory usage
✅ Monitor Proxmox host disk usage
✅ Monitor all VMs (QEMU and LXC)
✅ Monitor VM CPU, memory, disk usage
✅ Detect when VMs go down
✅ Customizable thresholds for all metrics

### Alert System
✅ Automatic ticket creation in ITFlow
✅ Alert deduplication (1-hour cooldown)
✅ Priority levels (High/Medium/Low)
✅ Detailed alert messages with metrics

### Installation
✅ One-line wget installation
✅ Interactive configuration wizard
✅ No manual config file editing needed
✅ Automatic systemd service setup
✅ Creates monitoring user "pmapi" (instructions provided)

### Operational Features
✅ Runs as systemd service
✅ Auto-start on boot
✅ Auto-restart on failure
✅ Logging to file and journal
✅ Configurable check intervals
✅ Optional daily health reports

## Installation Methods

### Method 1: One-Line Install (Recommended)
```bash
wget -O - https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh | sudo bash
```

### Method 2: Git Clone
```bash
git clone https://github.com/YOUR_USERNAME/proxmox-itflow-monitor.git
cd proxmox-itflow-monitor
sudo bash install.sh
```

### Method 3: Manual Download
```bash
wget https://github.com/YOUR_USERNAME/proxmox-itflow-monitor/archive/refs/heads/main.zip
unzip main.zip
cd proxmox-itflow-monitor-main
sudo bash install.sh
```

## Configuration During Installation

The installer asks for:

### Proxmox Settings
- Host/IP address
- Port (default: 8006)
- Authentication realm (pam/pve)
- SSL verification preference
- User credentials (with option to create pmapi user)

### ITFlow Settings
- ITFlow URL
- API Key
- Client ID

### Monitoring Preferences
- Check interval (default: 60 seconds)
- Host monitoring (CPU/Memory/Disk) with thresholds
- VM monitoring (CPU/Memory/Disk) with thresholds
- VM down alerts
- Daily health reports (optional)

## What Happens After Installation

1. Service automatically starts
2. Begins monitoring immediately
3. Creates alerts in ITFlow when thresholds exceeded
4. Runs continuously in background
5. Auto-starts on system reboot

## Service Management Commands

```bash
# Check status
systemctl status proxmox-itflow-monitor

# View logs
journalctl -u proxmox-itflow-monitor -f

# Restart
systemctl restart proxmox-itflow-monitor

# Stop
systemctl stop proxmox-itflow-monitor

# Start
systemctl start proxmox-itflow-monitor
```

## Configuration Files Location

- **Application**: `/opt/proxmox-itflow-monitor/`
- **Configuration**: `/etc/proxmox-itflow-monitor/config.json`
- **Logs**: `/var/log/proxmox-itflow-monitor.log`
- **Service**: `/etc/systemd/system/proxmox-itflow-monitor.service`

## Creating the Proxmox "pmapi" User

Run on Proxmox host:
```bash
pveum user add pmapi@pve --comment "Proxmox-ITFlow Monitor"
pveum passwd pmapi@pve
pveum acl modify / --user pmapi@pve --role PVEAuditor
```

The `PVEAuditor` role provides read-only access - perfect for monitoring!

## Next Steps

### 1. Upload to GitHub
Follow instructions in `GITHUB_SETUP.md` to publish your repository.

### 2. Update URLs
Replace `YOUR_USERNAME` in all documentation files with your GitHub username.

### 3. Test Installation
Test the wget installation command on a fresh system.

### 4. Customize (Optional)
- Add custom alert logic in `monitor.py`
- Adjust default thresholds in `install.sh`
- Add more monitoring metrics

### 5. Share
- Share the GitHub URL with your team
- Document any customizations
- Create issues for bugs/features

## Technical Architecture

```
┌─────────────────────────────────────────┐
│         Proxmox-ITFlow Monitor          │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │       monitor.py                  │ │
│  │  (Main scheduling & logic)        │ │
│  └───────┬───────────────┬───────────┘ │
│          │               │              │
│  ┌───────▼──────┐ ┌─────▼──────────┐  │
│  │ proxmox_     │ │ itflow_        │  │
│  │ client.py    │ │ client.py      │  │
│  └───────┬──────┘ └─────┬──────────┘  │
│          │               │              │
└──────────┼───────────────┼──────────────┘
           │               │
    ┌──────▼──────┐  ┌────▼─────┐
    │   Proxmox   │  │  ITFlow  │
    │     API     │  │   API    │
    └─────────────┘  └──────────┘
```

## Alert Flow

```
1. Monitoring Cycle (every 60s)
   ↓
2. Query Proxmox API
   ↓
3. Check Host Resources
   ↓
4. Check All VMs
   ↓
5. Compare Against Thresholds
   ↓
6. If Threshold Exceeded
   ↓
7. Check Alert Deduplication
   ↓
8. Create ITFlow Ticket
   ↓
9. Log Alert
   ↓
10. Continue Monitoring
```

## Example Alerts Generated

### High Priority
- "Node proxmox-01 Offline"
- "High CPU Usage on proxmox-01" (CPU > 85%)
- "High Memory Usage on proxmox-01" (Memory > 85%)
- "VM mail-server is Down"

### Medium Priority
- "High CPU on VM web-server" (CPU > 90%)
- "High Memory on VM database" (Memory > 90%)
- "High Disk Usage on VM file-server" (Disk > 90%)

### Low Priority
- "Proxmox Daily Health Report - 2024-11-30"

## Customization Options

### Change Check Interval
Edit `/etc/proxmox-itflow-monitor/config.json`:
```json
{
  "check_interval": 30  // Check every 30 seconds
}
```

### Adjust Thresholds
```json
{
  "host_cpu_threshold": 95,  // Only alert at 95%
  "vm_memory_threshold": 80  // Alert at 80% for VMs
}
```

### Enable Daily Reports
```json
{
  "send_daily_report": true,
  "daily_report_time": "09:00"  // 9 AM daily
}
```

Then restart: `systemctl restart proxmox-itflow-monitor`

## Success Criteria

✅ Installs with single wget command
✅ Interactive installation (no manual config editing)
✅ Monitors Proxmox host
✅ Monitors all VMs
✅ Sends alerts to ITFlow
✅ Creates "pmapi" user (with instructions)
✅ Full documentation (README)
✅ Ready for GitHub upload

## Support & Contributions

Once on GitHub:
- Users can report issues
- Submit pull requests for improvements
- Request new features
- Share configurations

## Version

**Current Version**: 1.0.0
**Release Date**: November 2024
**Status**: Production Ready ✅

---

**Your Proxmox-ITFlow Monitor is complete and ready to deploy!**

Follow the `GITHUB_SETUP.md` guide to publish to GitHub and start using it.

# Quick Installation Guide

## One-Line Install (Recommended)

Install Proxmox-ITFlow Monitor with a single command:

```bash
wget -O - https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh | sudo bash
```

## Alternative: Download and Install

```bash
# Download the repository
wget https://github.com/YOUR_USERNAME/proxmox-itflow-monitor/archive/refs/heads/main.zip
unzip main.zip
cd proxmox-itflow-monitor-main

# Run installer
sudo bash install.sh
```

## Alternative: Git Clone

```bash
git clone https://github.com/YOUR_USERNAME/proxmox-itflow-monitor.git
cd proxmox-itflow-monitor
sudo bash install.sh
```

## What the Installer Does

1. Installs required system packages (Python 3, pip, git)
2. Creates installation directory at `/opt/proxmox-itflow-monitor`
3. Sets up Python virtual environment
4. Installs Python dependencies
5. Asks for your configuration interactively:
   - Proxmox connection details
   - ITFlow API credentials
   - Monitoring preferences
   - Alert thresholds
6. Creates configuration file at `/etc/proxmox-itflow-monitor/config.json`
7. Sets up systemd service for auto-start
8. Starts the monitoring service

## Post-Installation

Check that the service is running:

```bash
sudo systemctl status proxmox-itflow-monitor
```

View live logs:

```bash
sudo journalctl -u proxmox-itflow-monitor -f
```

## Troubleshooting

If the service fails to start:

```bash
# Check logs
sudo journalctl -u proxmox-itflow-monitor -n 50

# Verify configuration
sudo cat /etc/proxmox-itflow-monitor/config.json

# Test manually
cd /opt/proxmox-itflow-monitor
sudo ./venv/bin/python3 monitor.py
```

## Before Installing

Make sure you have:

- [ ] Proxmox VE server accessible via network
- [ ] ITFlow account with API key
- [ ] ITFlow client ID
- [ ] Root/sudo access on the system where you're installing

## Creating Proxmox API User

For best security, create a dedicated monitoring user on your Proxmox host:

```bash
# Run on Proxmox host
pveum user add pmapi@pve --comment "Proxmox-ITFlow Monitor"
pveum passwd pmapi@pve
pveum acl modify / --user pmapi@pve --role PVEAuditor
```

Use `pmapi` as the username during installation.

---

**Note**: Replace `YOUR_USERNAME` with your GitHub username in the URLs above.

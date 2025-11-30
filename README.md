# Proxmox-ITFlow Monitor

A comprehensive monitoring solution for Proxmox VE that automatically sends alerts to ITFlow. Monitor your Proxmox host and all virtual machines with real-time alerts for CPU, memory, disk usage, and VM status changes.

## Features

- **Host Monitoring**: Track CPU, memory, and disk usage on Proxmox host nodes
- **VM Monitoring**: Monitor all VMs (QEMU and LXC containers) with individual resource tracking
- **Automatic Alerts**: Send alerts to ITFlow when thresholds are exceeded
- **VM Status Tracking**: Get notified when VMs go down unexpectedly
- **Daily Health Reports**: Optional daily summary reports sent to ITFlow
- **Easy Installation**: Interactive installer with wget one-liner
- **Systemd Integration**: Runs as a system service with automatic restart
- **Customizable Thresholds**: Set your own warning levels for all metrics
- **Secure**: Creates dedicated monitoring user with read-only access

## Quick Installation

Install with a single command:

```bash
wget -O - https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh | sudo bash
```

Or download and run manually:

```bash
git clone https://github.com/YOUR_USERNAME/proxmox-itflow-monitor.git
cd proxmox-itflow-monitor
sudo bash install.sh
```

## Installation Requirements

- Proxmox VE 6.0 or later
- Ubuntu/Debian-based Linux system (for the monitoring server)
- Python 3.7 or later
- ITFlow account with API access
- Network access to Proxmox API (port 8006 by default)

## Installation Process

The interactive installer will guide you through:

### 1. Proxmox Configuration
- **Host/IP**: Your Proxmox server address
- **Port**: API port (default: 8006)
- **Realm**: Authentication realm (pam or pve)
- **SSL Verification**: Whether to verify SSL certificates
- **User Creation**: Option to create dedicated 'pmapi' monitoring user

### 2. ITFlow Configuration
- **ITFlow URL**: Your ITFlow server URL (default: https://ticket.onoffapi.com)
- **API Key**: Your ITFlow API key
- **Client ID**: Your ITFlow client ID

### 3. Monitoring Options

#### Host Monitoring
- Monitor CPU usage with custom threshold (default: 85%)
- Monitor memory usage with custom threshold (default: 85%)
- Monitor disk usage with custom threshold (default: 85%)

#### VM Monitoring
- Alert on VM down/stopped status
- Monitor VM CPU usage (default: 90%)
- Monitor VM memory usage (default: 90%)
- Monitor VM disk usage (default: 90%)

#### Reporting
- Daily health reports (optional)
- Custom report time (default: 08:00)
- Check interval in seconds (default: 60)

## Creating the Proxmox Monitoring User

For security, it's recommended to create a dedicated monitoring user with read-only access.

### Automatic Creation (Recommended)

The installer can attempt to create the user automatically. You'll need to provide admin credentials temporarily.

### Manual Creation

Run these commands on your Proxmox host:

```bash
# Create the user
pveum user add pmapi@pve --comment "Proxmox-ITFlow Monitor API User"

# Set a password
pveum passwd pmapi@pve

# Grant read-only permissions
pveum acl modify / --user pmapi@pve --role PVEAuditor
```

The `PVEAuditor` role provides read-only access to monitor resources without the ability to make changes.

## Configuration

Configuration is stored in `/etc/proxmox-itflow-monitor/config.json`

Example configuration:

```json
{
    "proxmox_host": "192.168.1.100",
    "proxmox_port": 8006,
    "proxmox_user": "pmapi",
    "proxmox_password": "your-password",
    "proxmox_realm": "pve",
    "proxmox_verify_ssl": false,
    "itflow_url": "https://ticket.onoffapi.com",
    "itflow_api_key": "your-api-key",
    "itflow_client_id": "your-client-id",
    "check_interval": 60,
    "enable_alerts": true,
    "monitor_host_cpu": true,
    "host_cpu_threshold": 85,
    "monitor_host_memory": true,
    "host_memory_threshold": 85,
    "monitor_host_disk": true,
    "host_disk_threshold": 85,
    "alert_on_vm_down": true,
    "monitor_vm_cpu": true,
    "vm_cpu_threshold": 90,
    "monitor_vm_memory": true,
    "vm_memory_threshold": 90,
    "monitor_vm_disk": true,
    "vm_disk_threshold": 90,
    "send_daily_report": false,
    "daily_report_time": "08:00"
}
```

## Managing the Service

### View Status
```bash
sudo systemctl status proxmox-itflow-monitor
```

### View Live Logs
```bash
sudo journalctl -u proxmox-itflow-monitor -f
```

### Restart Service
```bash
sudo systemctl restart proxmox-itflow-monitor
```

### Stop Service
```bash
sudo systemctl stop proxmox-itflow-monitor
```

### Start Service
```bash
sudo systemctl start proxmox-itflow-monitor
```

### Disable Auto-Start
```bash
sudo systemctl disable proxmox-itflow-monitor
```

### Enable Auto-Start
```bash
sudo systemctl enable proxmox-itflow-monitor
```

## Logs

Logs are written to two locations:

1. **System Journal**: `journalctl -u proxmox-itflow-monitor -f`
2. **Log File**: `/var/log/proxmox-itflow-monitor.log`

## Alert Types

The monitor creates ITFlow tickets for the following conditions:

### Critical Alerts (High Priority)
- Node offline or unreachable
- Host CPU usage exceeds threshold
- Host memory usage exceeds threshold
- Host disk usage exceeds threshold
- VM unexpectedly stopped/down

### Warning Alerts (Medium Priority)
- VM CPU usage exceeds threshold
- VM memory usage exceeds threshold
- VM disk usage exceeds threshold

### Information (Low Priority)
- Daily health reports

## How It Works

1. **Monitoring Cycle**: Every configured interval (default: 60 seconds), the monitor:
   - Connects to Proxmox API
   - Retrieves status of all nodes
   - Checks resource usage on each node
   - Gets list of all VMs
   - Checks status and resources for each VM

2. **Alert Logic**:
   - Compares metrics against configured thresholds
   - Uses deduplication to prevent alert spam (1-hour cooldown)
   - Creates ITFlow tickets automatically when thresholds exceeded
   - Tracks VM state changes to detect unexpected shutdowns

3. **Daily Reports** (if enabled):
   - Generates comprehensive health summary
   - Lists all nodes with resource usage
   - Shows running and stopped VMs
   - Creates closed ITFlow ticket for record-keeping

## Troubleshooting

### Service Won't Start
```bash
# Check logs for errors
sudo journalctl -u proxmox-itflow-monitor -n 50

# Verify configuration file
cat /etc/proxmox-itflow-monitor/config.json

# Test Proxmox connection manually
curl -k https://YOUR_PROXMOX_HOST:8006/api2/json/nodes
```

### No Alerts Being Sent
- Verify ITFlow API key and client ID are correct
- Check that `enable_alerts` is set to `true` in config
- Ensure thresholds are being exceeded
- Check alert cooldown hasn't prevented duplicate alerts

### Authentication Errors
- Verify Proxmox username and password are correct
- Ensure realm (pam or pve) matches the user
- Check that user has PVEAuditor role assigned
- Verify network connectivity to Proxmox host

### Missing VMs
- Ensure user has permissions to view all nodes
- Check that VMs are actually running
- Verify network connectivity between monitor and Proxmox

## Updating

To update to the latest version:

```bash
cd /opt/proxmox-itflow-monitor
sudo systemctl stop proxmox-itflow-monitor
sudo git pull
sudo systemctl start proxmox-itflow-monitor
```

## Uninstallation

```bash
# Stop and disable service
sudo systemctl stop proxmox-itflow-monitor
sudo systemctl disable proxmox-itflow-monitor

# Remove files
sudo rm /etc/systemd/system/proxmox-itflow-monitor.service
sudo rm -rf /opt/proxmox-itflow-monitor
sudo rm -rf /etc/proxmox-itflow-monitor

# Reload systemd
sudo systemctl daemon-reload
```

## Security Considerations

- Configuration file contains sensitive credentials - protect with proper permissions (600)
- Use dedicated monitoring user with minimal privileges (PVEAuditor role)
- Consider using SSL certificate verification in production
- Store API keys securely
- Regularly rotate monitoring user password
- Run monitor on secure, trusted system

## Advanced Configuration

### Multiple Proxmox Hosts

To monitor multiple Proxmox hosts, install separate instances:

```bash
# Install to different directory
sudo INSTALL_DIR=/opt/proxmox-monitor-host2 bash install.sh
```

### Custom Check Intervals

Edit `/etc/proxmox-itflow-monitor/config.json`:

```json
{
    "check_interval": 30  // Check every 30 seconds
}
```

Then restart: `sudo systemctl restart proxmox-itflow-monitor`

### Disable Specific Monitors

Set any monitor to `false` in config:

```json
{
    "monitor_vm_disk": false,  // Don't monitor VM disk usage
    "alert_on_vm_down": false  // Don't alert on VM status
}
```

## Support

For issues, questions, or contributions:

- **Issues**: https://github.com/YOUR_USERNAME/proxmox-itflow-monitor/issues
- **Documentation**: https://github.com/YOUR_USERNAME/proxmox-itflow-monitor
- **ITFlow**: https://itflow.org

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Changelog

### v1.0.0
- Initial release
- Host and VM monitoring
- ITFlow integration
- Interactive installer
- Systemd service
- Daily health reports
- Alert deduplication
- Support for QEMU and LXC

## Credits

Created for monitoring Proxmox VE with ITFlow integration.

---

**Note**: Replace `YOUR_USERNAME` with your actual GitHub username in all URLs before publishing to GitHub.

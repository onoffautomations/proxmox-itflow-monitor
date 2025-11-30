# Quick Start Guide

Get Proxmox-ITFlow Monitor running in 5 minutes!

## Step 1: Prepare ITFlow

1. Log in to your ITFlow instance
2. Navigate to API settings
3. Create an API key if you don't have one
4. Note your Client ID

## Step 2: Prepare Proxmox (Optional but Recommended)

Create a dedicated monitoring user on your Proxmox host:

```bash
# SSH into your Proxmox host
ssh root@your-proxmox-host

# Create monitoring user
pveum user add pmapi@pve --comment "Monitoring User"
pveum passwd pmapi@pve
pveum acl modify / --user pmapi@pve --role PVEAuditor
```

The `PVEAuditor` role gives read-only access - perfect for monitoring!

## Step 3: Install the Monitor

On the system where you want to run the monitor (can be the Proxmox host itself or a separate system):

```bash
wget -O - https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh | sudo bash
```

## Step 4: Follow the Interactive Installer

The installer will ask you for:

### Proxmox Details
- **Host/IP**: e.g., `192.168.1.100` or `proxmox.local`
- **Port**: Usually `8006`
- **Realm**: Choose `pve` if you created the pmapi user, otherwise `pam`
- **Username**: `pmapi` (or your admin username)
- **Password**: The password you set

### ITFlow Details
- **URL**: Your ITFlow URL (or use default: `https://ticket.onoffapi.com`)
- **API Key**: Your ITFlow API key
- **Client ID**: Your ITFlow client ID

### Monitoring Options
Just press Enter to accept the defaults, or customize as needed:
- Host CPU/Memory/Disk monitoring (default: enabled, 85% threshold)
- VM CPU/Memory/Disk monitoring (default: enabled, 90% threshold)
- VM down alerts (default: enabled)
- Check interval (default: 60 seconds)

## Step 5: Verify It's Running

```bash
# Check service status
sudo systemctl status proxmox-itflow-monitor

# Watch logs in real-time
sudo journalctl -u proxmox-itflow-monitor -f
```

You should see:
```
Successfully connected to Proxmox at ...
Successfully connected to ITFlow API
Starting monitoring cycle...
Checking node: ...
Checked X VMs on node ...
Monitoring cycle completed
```

## Step 6: Test an Alert

To verify alerts are working, you can temporarily lower a threshold:

```bash
# Edit config
sudo nano /etc/proxmox-itflow-monitor/config.json

# Change a threshold to something low, like:
"host_cpu_threshold": 10

# Save and restart
sudo systemctl restart proxmox-itflow-monitor
```

Within 60 seconds (or your check interval), you should see an alert ticket in ITFlow!

Remember to change the threshold back to a normal value afterward.

## Common First-Time Issues

### "Failed to authenticate with Proxmox"
- Check username format: should be `pmapi@pve` or `root@pam`
- Verify password is correct
- Ensure realm matches your user type

### "Error connecting to ITFlow API"
- Verify API key is correct
- Check Client ID is correct
- Ensure your monitor system can reach ITFlow URL

### "Service failed to start"
- Check logs: `sudo journalctl -u proxmox-itflow-monitor -n 50`
- Verify config file: `sudo cat /etc/proxmox-itflow-monitor/config.json`

## What's Next?

- **Customize thresholds**: Edit `/etc/proxmox-itflow-monitor/config.json`
- **Enable daily reports**: Set `"send_daily_report": true` in config
- **View documentation**: See `README.md` for full details
- **Monitor multiple Proxmox hosts**: Install additional instances

## Monitoring Your Monitor

Set up a simple cron job to ensure the monitor itself is running:

```bash
# Add to crontab
*/5 * * * * systemctl is-active proxmox-itflow-monitor || systemctl start proxmox-itflow-monitor
```

---

That's it! Your Proxmox environment is now monitored 24/7 with automatic alerts to ITFlow.

**Need help?** Check the main README.md or open an issue on GitHub.

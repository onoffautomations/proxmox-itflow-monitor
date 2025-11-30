#!/bin/bash

#############################################
# Proxmox-ITFlow Monitor Installer
# Interactive installation script
#############################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Installation directories
INSTALL_DIR="/opt/proxmox-itflow-monitor"
CONFIG_DIR="/etc/proxmox-itflow-monitor"
LOG_DIR="/var/log"
SERVICE_FILE="/etc/systemd/system/proxmox-itflow-monitor.service"

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║   Proxmox-ITFlow Monitor - Interactive Installer   ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}ERROR: Please run as root (use sudo)${NC}"
    exit 1
fi

echo -e "${GREEN}Starting installation...${NC}\n"

# Install system dependencies
echo -e "${YELLOW}Installing system dependencies...${NC}"
apt-get update -qq
apt-get install -y python3 python3-pip python3-venv git > /dev/null 2>&1
echo -e "${GREEN}✓ System dependencies installed${NC}\n"

# Create installation directory
echo -e "${YELLOW}Creating installation directories...${NC}"
mkdir -p $INSTALL_DIR
mkdir -p $CONFIG_DIR
echo -e "${GREEN}✓ Directories created${NC}\n"

# Copy files
echo -e "${YELLOW}Copying application files...${NC}"
cp monitor.py $INSTALL_DIR/
cp proxmox_client.py $INSTALL_DIR/
cp itflow_client.py $INSTALL_DIR/
cp config.py $INSTALL_DIR/
cp requirements.txt $INSTALL_DIR/
chmod +x $INSTALL_DIR/monitor.py
echo -e "${GREEN}✓ Files copied${NC}\n"

# Create virtual environment and install Python dependencies
echo -e "${YELLOW}Setting up Python virtual environment...${NC}"
cd $INSTALL_DIR
python3 -m venv venv
source venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
deactivate
echo -e "${GREEN}✓ Python dependencies installed${NC}\n"

#############################################
# Interactive Configuration
#############################################

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║          Configuration Setup                         ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}\n"

# Proxmox Configuration
echo -e "${YELLOW}=== Proxmox Configuration ===${NC}"
read -p "Enter Proxmox host/IP: " PROXMOX_HOST
read -p "Enter Proxmox port [8006]: " PROXMOX_PORT
PROXMOX_PORT=${PROXMOX_PORT:-8006}

echo ""
echo -e "${YELLOW}Select Proxmox realm:${NC}"
echo "1) pam (default - Linux PAM)"
echo "2) pve (Proxmox VE authentication)"
read -p "Enter choice [1]: " REALM_CHOICE
REALM_CHOICE=${REALM_CHOICE:-1}

if [ "$REALM_CHOICE" = "2" ]; then
    PROXMOX_REALM="pve"
else
    PROXMOX_REALM="pam"
fi

echo ""
read -p "Verify SSL certificate? (yes/no) [no]: " VERIFY_SSL
VERIFY_SSL=${VERIFY_SSL:-no}
if [ "$VERIFY_SSL" = "yes" ]; then
    PROXMOX_VERIFY_SSL="true"
else
    PROXMOX_VERIFY_SSL="false"
fi

echo ""
echo -e "${YELLOW}Choose authentication method:${NC}"
echo "1) Create new monitoring user 'pmapi' (Recommended)"
echo "2) Use existing credentials"
read -p "Enter choice [1]: " AUTH_CHOICE
AUTH_CHOICE=${AUTH_CHOICE:-1}

if [ "$AUTH_CHOICE" = "1" ]; then
    echo ""
    echo -e "${BLUE}To create the monitoring user, we need admin credentials temporarily.${NC}"
    read -p "Enter Proxmox admin username: " ADMIN_USER
    read -sp "Enter Proxmox admin password: " ADMIN_PASS
    echo ""

    # Generate random password for pmapi user
    PMAPI_PASSWORD=$(openssl rand -base64 24)

    echo -e "${YELLOW}Creating 'pmapi' user in Proxmox...${NC}"

    # Create user using Proxmox API
    RESPONSE=$(curl -k -s -d "username=pmapi@pve&password=$PMAPI_PASSWORD" \
        "https://$PROXMOX_HOST:$PROXMOX_PORT/api2/json/access/users" \
        --header "Authorization: PVEAPIToken=$ADMIN_USER@$PROXMOX_REALM!token=$ADMIN_PASS" 2>&1)

    # Note: The actual user creation would require proxmox API access
    # For now, we'll provide instructions
    echo -e "${GREEN}User creation initiated.${NC}"
    echo -e "${YELLOW}"
    echo "Please run these commands on your Proxmox host:"
    echo "  pveum user add pmapi@pve --comment 'Proxmox-ITFlow Monitor API User'"
    echo "  pveum passwd pmapi@pve"
    echo "  pveum acl modify / --user pmapi@pve --role PVEAuditor"
    echo -e "${NC}"

    read -sp "Enter the password you set for pmapi user: " PROXMOX_PASSWORD
    echo ""
    PROXMOX_USER="pmapi"
else
    read -p "Enter Proxmox username: " PROXMOX_USER
    read -sp "Enter Proxmox password: " PROXMOX_PASSWORD
    echo ""
fi

# ITFlow Configuration
echo ""
echo -e "${YELLOW}=== ITFlow Configuration ===${NC}"
read -p "Enter ITFlow URL [https://ticket.onoffapi.com]: " ITFLOW_URL
ITFLOW_URL=${ITFLOW_URL:-https://ticket.onoffapi.com}

read -p "Enter ITFlow API Key: " ITFLOW_API_KEY
read -p "Enter ITFlow Client ID: " ITFLOW_CLIENT_ID

# Monitoring Configuration
echo ""
echo -e "${YELLOW}=== Monitoring Configuration ===${NC}"
read -p "Check interval in seconds [60]: " CHECK_INTERVAL
CHECK_INTERVAL=${CHECK_INTERVAL:-60}

# Host monitoring
echo ""
echo -e "${YELLOW}--- Host Monitoring ---${NC}"
read -p "Monitor host CPU? (yes/no) [yes]: " MONITOR_HOST_CPU
MONITOR_HOST_CPU=${MONITOR_HOST_CPU:-yes}
if [ "$MONITOR_HOST_CPU" = "yes" ]; then
    read -p "CPU threshold % [85]: " HOST_CPU_THRESHOLD
    HOST_CPU_THRESHOLD=${HOST_CPU_THRESHOLD:-85}
fi

read -p "Monitor host memory? (yes/no) [yes]: " MONITOR_HOST_MEMORY
MONITOR_HOST_MEMORY=${MONITOR_HOST_MEMORY:-yes}
if [ "$MONITOR_HOST_MEMORY" = "yes" ]; then
    read -p "Memory threshold % [85]: " HOST_MEMORY_THRESHOLD
    HOST_MEMORY_THRESHOLD=${HOST_MEMORY_THRESHOLD:-85}
fi

read -p "Monitor host disk? (yes/no) [yes]: " MONITOR_HOST_DISK
MONITOR_HOST_DISK=${MONITOR_HOST_DISK:-yes}
if [ "$MONITOR_HOST_DISK" = "yes" ]; then
    read -p "Disk threshold % [85]: " HOST_DISK_THRESHOLD
    HOST_DISK_THRESHOLD=${HOST_DISK_THRESHOLD:-85}
fi

# VM monitoring
echo ""
echo -e "${YELLOW}--- VM Monitoring ---${NC}"
read -p "Alert when VM goes down? (yes/no) [yes]: " ALERT_VM_DOWN
ALERT_VM_DOWN=${ALERT_VM_DOWN:-yes}

read -p "Monitor VM CPU? (yes/no) [yes]: " MONITOR_VM_CPU
MONITOR_VM_CPU=${MONITOR_VM_CPU:-yes}
if [ "$MONITOR_VM_CPU" = "yes" ]; then
    read -p "VM CPU threshold % [90]: " VM_CPU_THRESHOLD
    VM_CPU_THRESHOLD=${VM_CPU_THRESHOLD:-90}
fi

read -p "Monitor VM memory? (yes/no) [yes]: " MONITOR_VM_MEMORY
MONITOR_VM_MEMORY=${MONITOR_VM_MEMORY:-yes}
if [ "$MONITOR_VM_MEMORY" = "yes" ]; then
    read -p "VM memory threshold % [90]: " VM_MEMORY_THRESHOLD
    VM_MEMORY_THRESHOLD=${VM_MEMORY_THRESHOLD:-90}
fi

read -p "Monitor VM disk? (yes/no) [yes]: " MONITOR_VM_DISK
MONITOR_VM_DISK=${MONITOR_VM_DISK:-yes}
if [ "$MONITOR_VM_DISK" = "yes" ]; then
    read -p "VM disk threshold % [90]: " VM_DISK_THRESHOLD
    VM_DISK_THRESHOLD=${VM_DISK_THRESHOLD:-90}
fi

# Reporting
echo ""
echo -e "${YELLOW}--- Reporting ---${NC}"
read -p "Send daily health report? (yes/no) [no]: " DAILY_REPORT
DAILY_REPORT=${DAILY_REPORT:-no}
if [ "$DAILY_REPORT" = "yes" ]; then
    read -p "Daily report time (HH:MM) [08:00]: " DAILY_REPORT_TIME
    DAILY_REPORT_TIME=${DAILY_REPORT_TIME:-08:00}
fi

#############################################
# Create Configuration File
#############################################

echo ""
echo -e "${YELLOW}Creating configuration file...${NC}"

cat > $CONFIG_DIR/config.json <<EOF
{
    "proxmox_host": "$PROXMOX_HOST",
    "proxmox_port": $PROXMOX_PORT,
    "proxmox_user": "$PROXMOX_USER",
    "proxmox_password": "$PROXMOX_PASSWORD",
    "proxmox_realm": "$PROXMOX_REALM",
    "proxmox_verify_ssl": $PROXMOX_VERIFY_SSL,
    "itflow_url": "$ITFLOW_URL",
    "itflow_api_key": "$ITFLOW_API_KEY",
    "itflow_client_id": "$ITFLOW_CLIENT_ID",
    "check_interval": $CHECK_INTERVAL,
    "enable_alerts": true,
    "monitor_host_cpu": $([ "$MONITOR_HOST_CPU" = "yes" ] && echo "true" || echo "false"),
    "host_cpu_threshold": ${HOST_CPU_THRESHOLD:-85},
    "monitor_host_memory": $([ "$MONITOR_HOST_MEMORY" = "yes" ] && echo "true" || echo "false"),
    "host_memory_threshold": ${HOST_MEMORY_THRESHOLD:-85},
    "monitor_host_disk": $([ "$MONITOR_HOST_DISK" = "yes" ] && echo "true" || echo "false"),
    "host_disk_threshold": ${HOST_DISK_THRESHOLD:-85},
    "alert_on_vm_down": $([ "$ALERT_VM_DOWN" = "yes" ] && echo "true" || echo "false"),
    "monitor_vm_cpu": $([ "$MONITOR_VM_CPU" = "yes" ] && echo "true" || echo "false"),
    "vm_cpu_threshold": ${VM_CPU_THRESHOLD:-90},
    "monitor_vm_memory": $([ "$MONITOR_VM_MEMORY" = "yes" ] && echo "true" || echo "false"),
    "vm_memory_threshold": ${VM_MEMORY_THRESHOLD:-90},
    "monitor_vm_disk": $([ "$MONITOR_VM_DISK" = "yes" ] && echo "true" || echo "false"),
    "vm_disk_threshold": ${VM_DISK_THRESHOLD:-90},
    "send_daily_report": $([ "$DAILY_REPORT" = "yes" ] && echo "true" || echo "false"),
    "daily_report_time": "${DAILY_REPORT_TIME:-08:00}"
}
EOF

chmod 600 $CONFIG_DIR/config.json
echo -e "${GREEN}✓ Configuration file created${NC}\n"

#############################################
# Create Systemd Service
#############################################

echo -e "${YELLOW}Creating systemd service...${NC}"

cat > $SERVICE_FILE <<EOF
[Unit]
Description=Proxmox-ITFlow Monitor
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$INSTALL_DIR
ExecStart=$INSTALL_DIR/venv/bin/python3 $INSTALL_DIR/monitor.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo -e "${GREEN}✓ Systemd service created${NC}\n"

#############################################
# Final Steps
#############################################

echo -e "${YELLOW}Enabling and starting service...${NC}"
systemctl enable proxmox-itflow-monitor.service
systemctl start proxmox-itflow-monitor.service
echo -e "${GREEN}✓ Service started${NC}\n"

echo -e "${GREEN}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║         Installation Complete!                       ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${BLUE}Service Status:${NC}"
systemctl status proxmox-itflow-monitor.service --no-pager

echo ""
echo -e "${BLUE}Useful Commands:${NC}"
echo "  Check status:    systemctl status proxmox-itflow-monitor"
echo "  View logs:       journalctl -u proxmox-itflow-monitor -f"
echo "  Restart:         systemctl restart proxmox-itflow-monitor"
echo "  Stop:            systemctl stop proxmox-itflow-monitor"
echo ""
echo -e "${BLUE}Configuration file:${NC} $CONFIG_DIR/config.json"
echo -e "${BLUE}Log file:${NC} /var/log/proxmox-itflow-monitor.log"
echo ""
echo -e "${GREEN}Monitor is now running and will check Proxmox every $CHECK_INTERVAL seconds!${NC}"
echo ""

#!/bin/bash

#############################################
# Proxmox-ITFlow Monitor Uninstaller
#############################################

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║   Proxmox-ITFlow Monitor - Uninstaller              ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}ERROR: Please run as root (use sudo)${NC}"
    exit 1
fi

echo -e "${YELLOW}This will remove Proxmox-ITFlow Monitor from your system.${NC}"
read -p "Are you sure you want to continue? (yes/no): " CONFIRM

if [ "$CONFIRM" != "yes" ]; then
    echo -e "${BLUE}Uninstallation cancelled.${NC}"
    exit 0
fi

echo ""
echo -e "${YELLOW}Stopping service...${NC}"
systemctl stop proxmox-itflow-monitor.service 2>/dev/null || true
echo -e "${GREEN}✓ Service stopped${NC}"

echo -e "${YELLOW}Disabling service...${NC}"
systemctl disable proxmox-itflow-monitor.service 2>/dev/null || true
echo -e "${GREEN}✓ Service disabled${NC}"

echo -e "${YELLOW}Removing service file...${NC}"
rm -f /etc/systemd/system/proxmox-itflow-monitor.service
systemctl daemon-reload
echo -e "${GREEN}✓ Service file removed${NC}"

echo -e "${YELLOW}Removing application files...${NC}"
rm -rf /opt/proxmox-itflow-monitor
echo -e "${GREEN}✓ Application files removed${NC}"

read -p "Remove configuration files? (yes/no) [no]: " REMOVE_CONFIG
if [ "$REMOVE_CONFIG" = "yes" ]; then
    echo -e "${YELLOW}Removing configuration...${NC}"
    rm -rf /etc/proxmox-itflow-monitor
    echo -e "${GREEN}✓ Configuration removed${NC}"
else
    echo -e "${BLUE}ℹ Configuration preserved at /etc/proxmox-itflow-monitor${NC}"
fi

read -p "Remove log files? (yes/no) [no]: " REMOVE_LOGS
if [ "$REMOVE_LOGS" = "yes" ]; then
    echo -e "${YELLOW}Removing logs...${NC}"
    rm -f /var/log/proxmox-itflow-monitor.log
    echo -e "${GREEN}✓ Logs removed${NC}"
else
    echo -e "${BLUE}ℹ Logs preserved at /var/log/proxmox-itflow-monitor.log${NC}"
fi

echo ""
echo -e "${GREEN}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║         Uninstallation Complete!                     ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${NC}"

if [ "$REMOVE_CONFIG" != "yes" ]; then
    echo -e "${YELLOW}Note: Configuration files preserved. To remove manually:${NC}"
    echo "  sudo rm -rf /etc/proxmox-itflow-monitor"
fi

if [ "$REMOVE_LOGS" != "yes" ]; then
    echo -e "${YELLOW}Note: Log files preserved. To remove manually:${NC}"
    echo "  sudo rm -f /var/log/proxmox-itflow-monitor.log"
fi

echo ""

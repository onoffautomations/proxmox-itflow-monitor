#!/usr/bin/env python3
"""Main monitoring script for Proxmox-ITFlow Monitor."""

import logging
import time
import schedule
from datetime import datetime
from config import Config
from proxmox_client import ProxmoxClient
from itflow_client import ITFlowClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/proxmox-itflow-monitor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class ProxmoxMonitor:
    """Main monitoring class."""

    def __init__(self):
        """Initialize the monitor."""
        self.config = Config()
        self.proxmox = None
        self.itflow = None
        self.alert_state = {}
        self.last_vm_states = {}
        self.initialize_clients()

    def initialize_clients(self):
        """Initialize Proxmox and ITFlow clients."""
        try:
            # Initialize Proxmox client
            self.proxmox = ProxmoxClient(
                host=self.config.get('proxmox_host'),
                user=self.config.get('proxmox_user'),
                password=self.config.get('proxmox_password'),
                port=self.config.get('proxmox_port', 8006),
                verify_ssl=self.config.get('proxmox_verify_ssl', False),
                realm=self.config.get('proxmox_realm', 'pam')
            )

            # Initialize ITFlow client
            self.itflow = ITFlowClient(
                api_url=self.config.get('itflow_url'),
                api_key=self.config.get('itflow_api_key'),
                client_id=self.config.get('itflow_client_id')
            )

            logger.info("Clients initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing clients: {e}")
            raise

    def send_alert(self, alert_key, title, message, priority="Medium"):
        """Send alert to ITFlow (with deduplication)."""
        if not self.config.get('enable_alerts', True):
            return

        # Check if we've already sent this alert
        if alert_key in self.alert_state:
            last_alert_time = self.alert_state[alert_key]
            # Only send alert again after 1 hour
            if (datetime.now() - last_alert_time).seconds < 3600:
                return

        # Send alert
        ticket_id = self.itflow.create_alert(title, message, priority)
        if ticket_id:
            self.alert_state[alert_key] = datetime.now()
            logger.info(f"Alert sent: {title}")

    def check_node_resources(self, node):
        """Check node resource usage and send alerts if needed."""
        resources = self.proxmox.get_node_resources(node)

        if not resources:
            self.send_alert(
                f"node_{node}_offline",
                f"Node {node} Offline",
                f"Unable to retrieve status for node {node}. The node may be offline.",
                priority="High"
            )
            return

        # Check CPU usage
        if self.config.get('monitor_host_cpu', True):
            cpu_threshold = self.config.get('host_cpu_threshold', 85)
            if resources['cpu_usage'] > cpu_threshold:
                self.send_alert(
                    f"node_{node}_high_cpu",
                    f"High CPU Usage on {node}",
                    f"Node {node} CPU usage is at {resources['cpu_usage']:.1f}% (threshold: {cpu_threshold}%)",
                    priority="High"
                )

        # Check memory usage
        if self.config.get('monitor_host_memory', True):
            mem_threshold = self.config.get('host_memory_threshold', 85)
            if resources['memory_usage'] > mem_threshold:
                self.send_alert(
                    f"node_{node}_high_memory",
                    f"High Memory Usage on {node}",
                    f"Node {node} memory usage is at {resources['memory_usage']:.1f}% (threshold: {mem_threshold}%)",
                    priority="High"
                )

        # Check disk usage
        if self.config.get('monitor_host_disk', True):
            disk_threshold = self.config.get('host_disk_threshold', 85)
            if resources['disk_usage'] > disk_threshold:
                self.send_alert(
                    f"node_{node}_high_disk",
                    f"High Disk Usage on {node}",
                    f"Node {node} disk usage is at {resources['disk_usage']:.1f}% (threshold: {disk_threshold}%)",
                    priority="High"
                )

    def check_vm_status(self, node, vm):
        """Check VM status and resources."""
        vm_key = f"{node}_{vm['vmid']}"

        # Check if VM went down
        if self.config.get('alert_on_vm_down', True):
            previous_status = self.last_vm_states.get(vm_key, {}).get('status')
            if previous_status == 'running' and vm['status'] != 'running':
                self.send_alert(
                    f"vm_{vm_key}_down",
                    f"VM {vm['name']} is Down",
                    f"VM {vm['name']} (ID: {vm['vmid']}) on node {node} has stopped running.\nPrevious status: {previous_status}\nCurrent status: {vm['status']}",
                    priority="High"
                )

        # Update last known state
        self.last_vm_states[vm_key] = {
            'status': vm['status'],
            'timestamp': datetime.now()
        }

        # Only check resources if VM is running
        if vm['status'] != 'running':
            return

        # Check CPU usage
        if self.config.get('monitor_vm_cpu', True):
            cpu_threshold = self.config.get('vm_cpu_threshold', 90)
            if vm['cpu_usage'] > cpu_threshold:
                self.send_alert(
                    f"vm_{vm_key}_high_cpu",
                    f"High CPU on VM {vm['name']}",
                    f"VM {vm['name']} (ID: {vm['vmid']}) CPU usage is at {vm['cpu_usage']:.1f}% (threshold: {cpu_threshold}%)",
                    priority="Medium"
                )

        # Check memory usage
        if self.config.get('monitor_vm_memory', True):
            mem_threshold = self.config.get('vm_memory_threshold', 90)
            if vm['memory_usage'] > mem_threshold:
                self.send_alert(
                    f"vm_{vm_key}_high_memory",
                    f"High Memory on VM {vm['name']}",
                    f"VM {vm['name']} (ID: {vm['vmid']}) memory usage is at {vm['memory_usage']:.1f}% (threshold: {mem_threshold}%)",
                    priority="Medium"
                )

        # Check disk usage
        if self.config.get('monitor_vm_disk', True):
            disk_threshold = self.config.get('vm_disk_threshold', 90)
            if vm.get('disk_usage', 0) > disk_threshold:
                self.send_alert(
                    f"vm_{vm_key}_high_disk",
                    f"High Disk Usage on VM {vm['name']}",
                    f"VM {vm['name']} (ID: {vm['vmid']}) disk usage is at {vm['disk_usage']:.1f}% (threshold: {disk_threshold}%)",
                    priority="Medium"
                )

    def monitor_cycle(self):
        """Perform one monitoring cycle."""
        logger.info("Starting monitoring cycle...")

        try:
            # Get all nodes
            nodes = self.proxmox.get_nodes()

            for node in nodes:
                node_name = node['node']
                logger.info(f"Checking node: {node_name}")

                # Check node resources
                self.check_node_resources(node_name)

                # Get all VMs on this node
                all_vms = self.proxmox.get_all_vms_status(node_name)

                # Check each VM
                for vm in all_vms:
                    self.check_vm_status(node_name, vm)

                logger.info(f"Checked {len(all_vms)} VMs on node {node_name}")

            logger.info("Monitoring cycle completed")

        except Exception as e:
            logger.error(f"Error in monitoring cycle: {e}")
            self.send_alert(
                "monitor_error",
                "Monitoring Error",
                f"An error occurred during monitoring: {str(e)}",
                priority="High"
            )

    def send_daily_report(self):
        """Send daily health report."""
        if not self.config.get('send_daily_report', False):
            return

        logger.info("Generating daily report...")

        try:
            nodes = self.proxmox.get_nodes()
            report = "# Proxmox Daily Health Report\n\n"
            report += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

            for node in nodes:
                node_name = node['node']
                resources = self.proxmox.get_node_resources(node_name)
                all_vms = self.proxmox.get_all_vms_status(node_name)

                report += f"## Node: {node_name}\n\n"
                report += f"- **CPU Usage:** {resources.get('cpu_usage', 0):.1f}%\n"
                report += f"- **Memory Usage:** {resources.get('memory_usage', 0):.1f}%\n"
                report += f"- **Disk Usage:** {resources.get('disk_usage', 0):.1f}%\n"
                report += f"- **Uptime:** {resources.get('uptime', 0) / 86400:.1f} days\n\n"

                running_vms = [vm for vm in all_vms if vm['status'] == 'running']
                stopped_vms = [vm for vm in all_vms if vm['status'] != 'running']

                report += f"### VMs: {len(running_vms)} running, {len(stopped_vms)} stopped\n\n"

                if running_vms:
                    report += "**Running VMs:**\n"
                    for vm in running_vms:
                        report += f"- {vm['name']} (ID: {vm['vmid']}) - CPU: {vm['cpu_usage']:.1f}%, RAM: {vm['memory_usage']:.1f}%\n"
                    report += "\n"

                if stopped_vms:
                    report += "**Stopped VMs:**\n"
                    for vm in stopped_vms:
                        report += f"- {vm['name']} (ID: {vm['vmid']}) - Status: {vm['status']}\n"
                    report += "\n"

            self.itflow.create_ticket(
                subject=f"Proxmox Daily Health Report - {datetime.now().strftime('%Y-%m-%d')}",
                description=report,
                priority="Low",
                status="Closed"
            )

            logger.info("Daily report sent")

        except Exception as e:
            logger.error(f"Error generating daily report: {e}")

    def run(self):
        """Run the monitoring service."""
        logger.info("Starting Proxmox-ITFlow Monitor...")

        # Test connections
        logger.info("Testing ITFlow connection...")
        if not self.itflow.test_connection():
            logger.error("Failed to connect to ITFlow. Please check configuration.")
            return

        # Schedule monitoring
        interval = self.config.get('check_interval', 60)
        schedule.every(interval).seconds.do(self.monitor_cycle)

        # Schedule daily report
        if self.config.get('send_daily_report', False):
            report_time = self.config.get('daily_report_time', '08:00')
            schedule.every().day.at(report_time).do(self.send_daily_report)

        # Run initial check
        self.monitor_cycle()

        # Main loop
        while True:
            try:
                schedule.run_pending()
                time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Shutting down monitor...")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(5)


if __name__ == "__main__":
    monitor = ProxmoxMonitor()
    monitor.run()

"""Proxmox API client module."""

import logging
from proxmoxer import ProxmoxAPI
from proxmoxer.core import AuthenticationError
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)


class ProxmoxClient:
    """Client for interacting with Proxmox API."""

    def __init__(self, host, user, password, port=8006, verify_ssl=False, realm='pam'):
        """Initialize Proxmox client."""
        self.host = host
        self.user = user
        self.port = port
        self.verify_ssl = verify_ssl
        self.realm = realm
        self.proxmox = None
        self._connect(password)

    def _connect(self, password):
        """Connect to Proxmox server."""
        try:
            self.proxmox = ProxmoxAPI(
                self.host,
                user=f"{self.user}@{self.realm}",
                password=password,
                port=self.port,
                verify_ssl=self.verify_ssl
            )
            logger.info(f"Successfully connected to Proxmox at {self.host}")
        except AuthenticationError:
            logger.error("Failed to authenticate with Proxmox")
            raise
        except Exception as e:
            logger.error(f"Error connecting to Proxmox: {e}")
            raise

    def create_monitoring_user(self, username="pmapi", password=None):
        """Create a dedicated monitoring user in Proxmox."""
        try:
            # Create user
            self.proxmox.access.users.post(
                userid=f"{username}@pve",
                password=password,
                comment="Proxmox-ITFlow Monitor API User"
            )

            # Assign permissions (PVEAuditor role for read-only access)
            self.proxmox.access.acl.put(
                path="/",
                roles="PVEAuditor",
                users=f"{username}@pve"
            )

            logger.info(f"Created monitoring user: {username}@pve")
            return True
        except Exception as e:
            logger.error(f"Error creating monitoring user: {e}")
            return False

    def get_nodes(self):
        """Get list of Proxmox nodes."""
        try:
            return self.proxmox.nodes.get()
        except Exception as e:
            logger.error(f"Error getting nodes: {e}")
            return []

    def get_node_status(self, node):
        """Get status of a specific node."""
        try:
            return self.proxmox.nodes(node).status.get()
        except Exception as e:
            logger.error(f"Error getting node status for {node}: {e}")
            return {}

    def get_vms(self, node):
        """Get list of VMs on a node."""
        try:
            qemu_vms = self.proxmox.nodes(node).qemu.get()
            lxc_containers = self.proxmox.nodes(node).lxc.get()
            return {
                'qemu': qemu_vms,
                'lxc': lxc_containers
            }
        except Exception as e:
            logger.error(f"Error getting VMs for node {node}: {e}")
            return {'qemu': [], 'lxc': []}

    def get_vm_status(self, node, vmid, vm_type='qemu'):
        """Get status of a specific VM."""
        try:
            if vm_type == 'qemu':
                return self.proxmox.nodes(node).qemu(vmid).status.current.get()
            else:  # lxc
                return self.proxmox.nodes(node).lxc(vmid).status.current.get()
        except Exception as e:
            logger.error(f"Error getting VM status for {vmid}: {e}")
            return {}

    def get_node_resources(self, node):
        """Get resource usage for a node."""
        try:
            status = self.get_node_status(node)
            if not status:
                return {}

            cpu_usage = (status.get('cpu', 0) * 100)
            memory_total = status.get('memory', {}).get('total', 1)
            memory_used = status.get('memory', {}).get('used', 0)
            memory_usage = (memory_used / memory_total * 100) if memory_total > 0 else 0

            disk_total = status.get('rootfs', {}).get('total', 1)
            disk_used = status.get('rootfs', {}).get('used', 0)
            disk_usage = (disk_used / disk_total * 100) if disk_total > 0 else 0

            return {
                'cpu_usage': round(cpu_usage, 2),
                'memory_usage': round(memory_usage, 2),
                'memory_total': memory_total,
                'memory_used': memory_used,
                'disk_usage': round(disk_usage, 2),
                'disk_total': disk_total,
                'disk_used': disk_used,
                'uptime': status.get('uptime', 0)
            }
        except Exception as e:
            logger.error(f"Error getting node resources for {node}: {e}")
            return {}

    def get_vm_resources(self, node, vmid, vm_type='qemu'):
        """Get resource usage for a VM."""
        try:
            status = self.get_vm_status(node, vmid, vm_type)
            if not status:
                return {}

            cpu_usage = status.get('cpu', 0) * 100
            memory_total = status.get('maxmem', 1)
            memory_used = status.get('mem', 0)
            memory_usage = (memory_used / memory_total * 100) if memory_total > 0 else 0

            disk_total = status.get('maxdisk', 0)
            disk_used = status.get('disk', 0)
            disk_usage = (disk_used / disk_total * 100) if disk_total > 0 else 0

            return {
                'vmid': vmid,
                'name': status.get('name', 'Unknown'),
                'status': status.get('status', 'unknown'),
                'cpu_usage': round(cpu_usage, 2),
                'memory_usage': round(memory_usage, 2),
                'memory_total': memory_total,
                'memory_used': memory_used,
                'disk_usage': round(disk_usage, 2),
                'disk_total': disk_total,
                'disk_used': disk_used,
                'uptime': status.get('uptime', 0),
                'type': vm_type
            }
        except Exception as e:
            logger.error(f"Error getting VM resources for {vmid}: {e}")
            return {}

    def get_all_vms_status(self, node):
        """Get status of all VMs on a node."""
        vms = self.get_vms(node)
        all_status = []

        for qemu_vm in vms.get('qemu', []):
            vm_status = self.get_vm_resources(node, qemu_vm['vmid'], 'qemu')
            if vm_status:
                all_status.append(vm_status)

        for lxc_vm in vms.get('lxc', []):
            vm_status = self.get_vm_resources(node, lxc_vm['vmid'], 'lxc')
            if vm_status:
                all_status.append(vm_status)

        return all_status

    def start_vm(self, node, vmid, vm_type='qemu'):
        """Start a VM."""
        try:
            if vm_type == 'qemu':
                self.proxmox.nodes(node).qemu(vmid).status.start.post()
            else:
                self.proxmox.nodes(node).lxc(vmid).status.start.post()
            logger.info(f"Started VM {vmid}")
            return True
        except Exception as e:
            logger.error(f"Error starting VM {vmid}: {e}")
            return False

    def stop_vm(self, node, vmid, vm_type='qemu'):
        """Stop a VM."""
        try:
            if vm_type == 'qemu':
                self.proxmox.nodes(node).qemu(vmid).status.stop.post()
            else:
                self.proxmox.nodes(node).lxc(vmid).status.stop.post()
            logger.info(f"Stopped VM {vmid}")
            return True
        except Exception as e:
            logger.error(f"Error stopping VM {vmid}: {e}")
            return False

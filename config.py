"""Configuration module for Proxmox-ITFlow Monitor."""

import json
import os
from pathlib import Path

CONFIG_FILE = "/etc/proxmox-itflow-monitor/config.json"

class Config:
    """Configuration manager for the monitoring tool."""

    def __init__(self):
        """Initialize configuration."""
        self.config = self.load_config()

    def load_config(self):
        """Load configuration from file."""
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        return {}

    def save_config(self, config_data):
        """Save configuration to file."""
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config_data, f, indent=4)
        self.config = config_data

    def get(self, key, default=None):
        """Get configuration value."""
        return self.config.get(key, default)

    def set(self, key, value):
        """Set configuration value."""
        self.config[key] = value
        self.save_config(self.config)

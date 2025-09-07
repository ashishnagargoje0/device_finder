# Enhanced Network Device Discovery Tool

A comprehensive Python-based tool for discovering and analyzing nearby devices on Linux systems. This enhanced version combines network scanning, Bluetooth discovery, WiFi network detection, USB device enumeration, and local service analysis to provide complete network visibility.

## 🚀 Features

### 🌐 Network Device Discovery
- **Automatic Network Detection**: Automatically detects your local network range
- **Multi-threaded Ping Sweep**: Fast discovery of active devices (50 concurrent threads)
- **Extended Port Scanning**: Scans 20+ common ports including databases and web services
- **Service Detection**: Identifies running services (SSH, HTTP, RDP, MySQL, etc.)
- **Banner Grabbing**: Attempts to identify service versions and details
- **OS Fingerprinting**: Basic operating system detection based on open ports
- **Hostname Resolution**: Resolves device hostnames when available

### 🔧 Device Information
- **MAC Address Resolution**: Gets MAC addresses from ARP table
- **Manufacturer Identification**: Identifies device manufacturers using OUI database
- **Vulnerability Assessment**: Basic security checks for common vulnerabilities
- **Custom Network Ranges**: Supports custom CIDR notation for targeted scanning

### 📡 Wireless Device Discovery
- **Bluetooth Scanning**: Discovers nearby Bluetooth devices with names and MAC addresses
- **Enhanced WiFi Detection**: Shows WiFi networks with signal strength, security type, and frequency
- **Automatic Service Management**: Manages Bluetooth scanning states automatically

### 🔌 System Analysis
- **USB Device Enumeration**: Lists all connected USB devices with vendor/product IDs
- **Local Service Discovery**: Scans running network services on your machine
- **Network Interface Analysis**: Shows all network interfaces with IP addresses and MAC addresses

### 📊 Reporting & Analysis
- **HTML Reports**: Generates professional HTML reports with CSS styling
- **JSON Export**: Detailed JSON output for programmatic analysis
- **Scan History**: Maintains history of previous scans (last 10 scans)
- **Baseline Monitoring**: Compare current scans with saved baselines to detect changes
- **Security Reporting**: Highlights potential security risks and vulnerabilities

## 🛠 Prerequisites

### System Requirements
- **Operating System**: Linux (tested on Ubuntu, Debian, Kali Linux, CentOS, Arch)
- **Python**: Python 3.6 or higher
- **Privileges**: Regular user privileges (sudo recommended for full functionality)

### Required System Tools
The tool uses standard Linux utilities:

```bash
# Network utilities (usually pre-installed)
ping, arp, ip, ss

# Bluetooth support
bluetoothctl    # Part of bluez package

# WiFi support  
nmcli          # Part of NetworkManager

# USB enumeration
lsusb          # Part of usbutils
```

### Installing Missing Dependencies

**Ubuntu/Debian:**
```bash
# Install all dependencies
sudo apt-get update
sudo apt-get install python3 iputils-ping net-tools iproute2 bluez bluetooth network-manager usbutils

# Enable services
sudo systemctl enable bluetooth
sudo systemctl enable NetworkManager
```

**CentOS/RHEL/Fedora:**
```bash
# CentOS/RHEL
sudo yum install python3 iputils net-tools iproute bluez NetworkManager usbutils
# or Fedora
sudo dnf install python3 iputils net-tools iproute bluez NetworkManager usbutils

sudo systemctl enable bluetooth
sudo systemctl enable NetworkManager
```

**Arch Linux:**
```bash
sudo pacman -S python iputils net-tools iproute2 bluez bluez-utils networkmanager usbutils

sudo systemctl enable bluetooth
sudo systemctl enable NetworkManager
```

## 📥 Installation

### Method 1: Direct Download
```bash
# Download the script
wget https://raw.githubusercontent.com/yourusername/enhanced-device-finder/main/device_finder.py

# Make executable
chmod +x device_finder.py

# Test installation
python3 device_finder.py --help
```

### Method 2: Clone Repository
```bash
git clone https://github.com/yourusername/enhanced-device-finder.git
cd enhanced-device-finder
chmod +x device_finder.py
```

### Method 3: System-wide Installation
```bash
# Copy to system path
sudo cp device_finder.py /usr/local/bin/device-finder
sudo chmod +x /usr/local/bin/device-finder

# Now you can run from anywhere
device-finder --help
```

## 🎯 Usage

### Basic Usage Examples

**Complete Discovery (All Features):**
```bash
python3 device_finder.py
```

**Fast Network-Only Scan:**
```bash
python3 device_finder.py --fast
```

**Create Baseline for Monitoring:**
```bash
python3 device_finder.py --create-baseline
```

**Security-Focused Scan with Reporting:**
```bash
python3 device_finder.py --save-history --html-report security_audit.html --compare-baseline
```

### Command Line Options

```bash
# Network Configuration
--network, -n          Specify network range (e.g., "192.168.1.0/24")
--ports                 Custom port list (e.g., "22,80,443,8080")
--timeout               Port scan timeout in seconds (default: 0.8)

# Scan Control
--fast, -f              Fast scan (network only, no BT/WiFi/USB/services)
--no-bluetooth          Skip Bluetooth device scanning
--no-wifi               Skip WiFi network scanning  
--no-usb                Skip USB device enumeration
--no-services           Skip local service discovery

# Output Options
--output, -o            Export results to JSON file
--html-report           Generate HTML report file
--quiet, -q             Minimal output (summary only)
--verbose, -v           Detailed error output

# Monitoring Features
--save-history          Save scan results to history file
--compare-baseline      Compare current scan with baseline
--create-baseline       Create new baseline from current scan
```

### Advanced Usage Examples

**1. Network Security Audit:**
```bash
python3 device_finder.py --network 192.168.1.0/24 --save-history --html-report audit_$(date +%Y%m%d).html --compare-baseline
```

**2. Custom Port Scanning:**
```bash
python3 device_finder.py --ports "22,23,80,443,3389,5900,8080" --timeout 1.5
```

**3. Monitoring Mode:**
```bash
python3 device_finder.py --fast --compare-baseline --quiet
```

**4. USB Security Check:**
```bash
python3 device_finder.py --no-wifi --no-bluetooth --network 127.0.0.1/32
```

**5. Comprehensive Enterprise Scan:**
```bash
python3 device_finder.py --network 10.0.0.0/16 --save-history --html-report enterprise_scan.html --output enterprise_data.json
```

## 📋 Sample Output

### Console Output
```
=== Enhanced Network Device Discovery Tool ===
Target network: 10.59.106.146/24
Scan started at: 2025-09-07 14:30:25
Scanning network: 10.59.106.146/24
Found 3 active network devices

Gathering device information...
Scanning for Bluetooth devices...
Scanning for WiFi networks...
Scanning USB devices...
Scanning local services...

======================================================================
NETWORK DEVICES FOUND:
======================================================================

📍 IP: 10.59.106.1
   🏠 Hostname: router.local
   🔧 MAC: aa:bb:cc:dd:ee:ff
   🏭 Manufacturer: Cisco
   💻 OS Guess: Linux/Unix (SSH+HTTP)
   🔌 Open ports: 22, 53, 80, 443
   🛠️  Services:
      • 22(SSH) - OpenSSH 8.2
      • 53(DNS) 
      • 80(HTTP) - nginx/1.18.0
      • 443(HTTPS)

📍 IP: 10.59.106.146
   🔧 MAC: 12:34:56:78:90:ab
   🏭 Manufacturer: Dell
   💻 OS Guess: Windows (RDP detected)
   🔌 Open ports: 80, 135, 3389
   🛠️  Services:
      • 80(HTTP)
      • 135(RPC)
      • 3389(RDP)
   ⚠️  Security Notes:
      • RPC service - Potential security risk

======================================================================
BLUETOOTH DEVICES FOUND:
======================================================================
  📱 iPhone 13 (A0:7C:A8:5B:CC:A1)
  📱 AirPods Pro (4B:02:86:CA:0A:EA)

======================================================================
WIFI NETWORKS FOUND:
======================================================================
  📶 HomeNetwork-5G
      Signal: 85%
      Security: WPA2
      Frequency: 5240MHz
  📶 OfficeWiFi
      Signal: 65%
      Security: WPA3
      Frequency: 2437MHz

======================================================================
USB DEVICES FOUND:
======================================================================
  🔌 Bus 001 Device 003: USB Flash Drive 32GB
      ID: 0951:1666
  🔌 Bus 002 Device 002: Logitech Wireless Mouse
      ID: 046d:c52b

======================================================================
LOCAL NETWORK SERVICES:
======================================================================
  🌐 SSH on port 22 (tcp)
  🌐 HTTP on port 80 (tcp)
  🌐 DNS on port 53 (udp)

======================================================================
NETWORK INTERFACES:
======================================================================
  🌐 eth0:
      IP: 10.59.106.146/24
      MAC: 12:34:56:78:90:ab
  🌐 wlan0:
      IP: 192.168.1.100/24
      MAC: ab:cd:ef:12:34:56
```

### JSON Export Structure
```json
{
  "scan_info": {
    "timestamp": "2025-09-07T14:30:25.123456",
    "scanner_version": "2.0"
  },
  "network_devices": {
    "10.59.106.1": {
      "ip": "10.59.106.1",
      "hostname": "router.local",
      "mac": "aa:bb:cc:dd:ee:ff",
      "manufacturer": "Cisco",
      "os_guess": "Linux/Unix (SSH+HTTP)",
      "ports": [22, 53, 80, 443],
      "services": ["22(SSH) - OpenSSH 8.2", "53(DNS)", "80(HTTP) - nginx/1.18.0", "443(HTTPS)"]
    }
  },
  "bluetooth_devices": {
    "A0:7C:A8:5B:CC:A1": "iPhone 13"
  },
  "wifi_networks": {
    "HomeNetwork-5G": {
      "signal": "85%",
      "security": "WPA2",
      "frequency": "5240MHz"
    }
  },
  "usb_devices": {
    "Bus 001 Device 003": {
      "vendor_id": "0951",
      "product_id": "1666",
      "description": "USB Flash Drive 32GB",
      "id": "0951:1666"
    }
  },
  "local_services": {
    "tcp:22": {
      "protocol": "tcp",
      "port": 22,
      "address": "0.0.0.0",
      "service": "SSH"
    }
  },
  "network_interfaces": {
    "eth0": {
      "ips": ["10.59.106.146/24"],
      "mac": "12:34:56:78:90:ab"
    }
  }
}
```

## 🔒 Security Features

### Vulnerability Detection
The tool automatically checks for common security issues:
- **Unencrypted Protocols**: Detects Telnet, unencrypted FTP
- **Risky Services**: Identifies RPC, unprotected SMB
- **Open Database Ports**: Flags exposed MySQL, PostgreSQL, MongoDB
- **Remote Access**: Detects RDP, VNC services

### Baseline Monitoring
```bash
# Create initial baseline
python3 device_finder.py --create-baseline

# Regular monitoring (compare with baseline)
python3 device_finder.py --compare-baseline --quiet

# Example baseline comparison output:
# BASELINE COMPARISON:
# NEW DEVICES DETECTED: 192.168.1.150
# MISSING DEVICES: 192.168.1.100
```

### Scan History Tracking
- Automatically maintains last 10 scan results
- Stored in `scan_history.json`
- Useful for forensic analysis and trend monitoring

## ⚡ Performance

### Speed Optimization
- **Multi-threading**: 50 concurrent ping operations
- **Efficient Port Scanning**: Optimized timeout settings
- **Selective Scanning**: Option to disable unnecessary scans
- **Fast Mode**: Network-only scanning for quick checks

### Typical Performance
- **Small Network** (254 hosts): 15-45 seconds
- **Large Network** (4096 hosts): 2-8 minutes
- **Fast Mode**: 5-15 seconds for network scan only
- **Memory Usage**: <50MB RAM typical

## 🛠 Troubleshooting

### Common Issues and Solutions

**1. Permission Denied Errors:**
```bash
# Add user to necessary groups
sudo usermod -a -G bluetooth,netdev $USER

# Or run with sudo for full functionality
sudo python3 device_finder.py
```

**2. Command Not Found:**
```bash
# Check required tools
which ping arp ip bluetoothctl nmcli lsusb

# Install missing tools (Ubuntu/Debian)
sudo apt-get install iputils-ping net-tools iproute2 bluez network-manager usbutils
```

**3. Bluetooth Scanning Fails:**
```bash
# Check Bluetooth service
sudo systemctl status bluetooth
sudo systemctl start bluetooth

# Reset Bluetooth if needed
sudo systemctl restart bluetooth
```

**4. WiFi Scanning Empty:**
```bash
# Check NetworkManager
sudo systemctl status NetworkManager
sudo systemctl restart NetworkManager

# Try manual WiFi scan
nmcli device wifi list
```

**5. No Network Devices Found:**
```bash
# Manually specify network range
python3 device_finder.py --network 192.168.1.0/24

# Check your network configuration
ip route show default
```

**6. USB Devices Not Detected:**
```bash
# Check if lsusb is available
lsusb

# Install usbutils if missing
sudo apt-get install usbutils  # Ubuntu/Debian
```

**7. Port Scanning Too Slow:**
```bash
# Reduce timeout for faster scanning
python3 device_finder.py --timeout 0.3

# Use fast mode for network only
python3 device_finder.py --fast
```

## 🎨 Customization

### Adding Custom Ports
Edit the `common_ports` list in the script:
```python
common_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 1723, 3389, 5900, 8080, 8443, 3306, 5432, 6379, 27017, 9200, 5672]  # Add your ports
```

### Adding Manufacturer Detection
Extend the `oui_database` dictionary:
```python
self.oui_database = {
    "00:50:56": "VMware",
    "ac:de:48": "Apple",
    "XX:XX:XX": "Your Device",  # Add new entries
    # ... more entries
}
```

### Custom Service Detection
Add entries to `service_ports`:
```python
self.service_ports = {
    22: "SSH", 80: "HTTP", 443: "HTTPS",
    8080: "HTTP-Alt", 9200: "Elasticsearch",
    5672: "RabbitMQ",  # Add custom services
    # ... more services
}
```

## 🔧 Integration

### Use as Python Module
```python
from device_finder import DeviceDiscovery

scanner = DeviceDiscovery()
scanner.discover_all(network_range="192.168.1.0/24")

# Access results
devices = scanner.devices
bluetooth = scanner.bluetooth_devices
```

### Automated Monitoring Script
```bash
#!/bin/bash
# monitor_network.sh
cd /path/to/scanner
python3 device_finder.py --compare-baseline --quiet --save-history
if [ $? -ne 0 ]; then
    echo "Network changes detected!" | mail -s "Network Alert" admin@company.com
fi
```

### Cron Job Setup
```bash
# Add to crontab for regular monitoring
crontab -e

# Scan every hour
0 * * * * /usr/bin/python3 /path/to/device_finder.py --fast --compare-baseline --quiet

# Daily comprehensive scan
0 2 * * * /usr/bin/python3 /path/to/device_finder.py --save-history --html-report /var/log/daily_scan_$(date +\%Y\%m\%d).html
```

## 📝 Use Cases

### 1. Network Administration
- **Asset Discovery**: Find all devices on corporate networks
- **Service Inventory**: Catalog running services across infrastructure
- **Change Detection**: Monitor for unauthorized devices

### 2. Security Auditing
- **Vulnerability Assessment**: Identify exposed services
- **Rogue Device Detection**: Find unauthorized devices
- **Security Monitoring**: Track security-relevant changes

### 3. Forensic Analysis
- **Incident Response**: Document network state during incidents
- **Evidence Collection**: Generate detailed network reports
- **Timeline Analysis**: Use scan history for investigations

### 4. Home Network Management
- **Device Inventory**: Track family devices and IoT gadgets
- **Performance Monitoring**: Identify bandwidth-heavy devices
- **Security Checks**: Ensure home network security

### 5. Penetration Testing
- **Reconnaissance**: Initial network discovery
- **Service Enumeration**: Identify potential attack vectors
- **Network Mapping**: Document network topology

## 📊 Reports

### HTML Report Features
- **Professional Styling**: Clean, readable format
- **Device Summary**: Overview statistics
- **Security Highlights**: Automatic vulnerability flagging
- **Timestamp Tracking**: When scans were performed
- **Export Friendly**: Easy to share with stakeholders

### JSON Export Benefits
- **Programmatic Analysis**: Easy to parse with scripts
- **Database Import**: Can be imported into databases
- **API Integration**: Use with monitoring systems
- **Historical Tracking**: Compare scans over time

## 🤝 Contributing

We welcome contributions! Areas for improvement:

### High Priority
- **Additional OS Detection**: Improve operating system fingerprinting
- **Service Banner Analysis**: Better service version detection
- **IPv6 Support**: Add IPv6 network scanning
- **Database Integration**: Direct database logging

### Medium Priority
- **GUI Interface**: Web-based or desktop GUI
- **Additional Export Formats**: CSV, XML support
- **Enhanced WiFi Analysis**: WPS detection, hidden network discovery
- **Performance Optimization**: Faster scanning algorithms

### Low Priority
- **Mobile Device Detection**: Better smartphone/tablet identification
- **Cloud Integration**: AWS/Azure/GCP integration
- **Advanced Reporting**: Graphs and charts
- **Plugin Architecture**: Extensible scanning modules

## 📄 License

This project is licensed under the MIT License:

```
MIT License

Copyright (c) 2025 Enhanced Device Discovery Tool

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 📞 Support

### Getting Help
- **Issues**: Create an issue on GitHub with detailed information
- **Questions**: Check existing issues or start a discussion
- **Documentation**: Refer to this README and inline code comments

### Bug Reports
When reporting bugs, please include:
- Operating system and version
- Python version (`python3 --version`)
- Complete error message
- Command used that caused the error
- Network environment details (if relevant)

### Feature Requests
For new features, please describe:
- Use case and benefits
- Expected behavior
- Any relevant technical details

## 🔄 Changelog

### Version 2.0.0 (Current)
- ✅ **Enhanced Network Discovery**: Extended port scanning, service detection
- ✅ **USB Device Enumeration**: Complete USB device discovery
- ✅ **Local Service Analysis**: Running service detection
- ✅ **Security Assessment**: Basic vulnerability checking
- ✅ **HTML Reporting**: Professional report generation
- ✅ **Baseline Monitoring**: Change detection capabilities
- ✅ **Scan History**: Automatic history tracking
- ✅ **Manufacturer Detection**: MAC to manufacturer mapping
- ✅ **OS Fingerprinting**: Basic operating system detection
- ✅ **Enhanced CLI**: More command-line options

### Version 1.0.0
- ✅ Basic network device discovery
- ✅ Bluetooth device scanning
- ✅ WiFi network detection
- ✅ JSON export functionality
- ✅ Command-line interface

### Planned Version 2.1.0
- 🔲 IPv6 support
- 🔲 GUI interface
- 🔲 Database integration
- 🔲 Enhanced service detection
- 🔲 Performance improvements

## ⚠️ Disclaimer

**Important Legal Notice:**

This tool is designed for legitimate network administration, security testing, and educational purposes only. Users are solely responsible for ensuring they have proper authorization before scanning any networks.

### Legal Compliance
- Only scan networks you own or have explicit permission to test
- Respect privacy laws and regulations in your jurisdiction
- Comply with your organization's security policies
- Do not use for unauthorized network reconnaissance

### Ethical Usage
- Obtain written permission for security testing
- Respect rate limits to avoid network disruption  
- Report discovered vulnerabilities responsibly
- Use findings to improve security, not exploit weaknesses

### Liability
The authors and contributors are not responsible for:
- Misuse of this tool for illegal activities
- Network damage caused by scanning activities
- Privacy violations or data breaches
- Legal consequences of unauthorized network scanning

**Use responsibly and ethically.**

## 🌟 Acknowledgments

- Built with standard Linux utilities and Python
- Inspired by network administration and security best practices
- Thanks to the open-source community for tools and libraries used
- Special thanks to contributors and users providing feedback

---

**For the latest version and updates, visit: [GitHub Repository](https://github.com/yourusername/enhanced-device-finder)**# device_finder

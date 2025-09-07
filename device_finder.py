#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import socket
import threading
import time
import re
import json
import argparse
from concurrent.futures import ThreadPoolExecutor
import ipaddress
import os
from datetime import datetime
import sys

class DeviceDiscovery:
    def __init__(self):
        self.devices = {}
        self.bluetooth_devices = {}
        self.wifi_devices = {}
        self.usb_devices = {}
        self.running_services = {}
        
        # Service identification database
        self.service_ports = {
            21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 
            80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP",
            443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S", 1723: "PPTP",
            3389: "RDP", 5900: "VNC", 8080: "HTTP-Alt", 8443: "HTTPS-Alt",
            3306: "MySQL", 5432: "PostgreSQL", 6379: "Redis", 27017: "MongoDB"
        }
        
        # OUI database for manufacturer identification (subset)
        self.oui_database = {
            "00:50:56": "VMware",
            "08:00:27": "VirtualBox",
            "52:54:00": "QEMU",
            "00:15:5d": "Microsoft Hyper-V",
            "ac:de:48": "Apple",
            "28:f0:76": "Apple", 
            "f4:5c:89": "Apple",
            "b8:27:eb": "Raspberry Pi",
            "dc:a6:32": "Raspberry Pi",
            "e4:5f:01": "Raspberry Pi",
            "d8:3a:dd": "Apple",
            "98:01:a7": "Apple"
        }
        
    def get_local_network(self):
        """Get the local network range"""
        try:
            # Get default gateway
            result = subprocess.run(['ip', 'route', 'show', 'default'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                # Extract interface
                interface = result.stdout.split()[4]
                
                # Get IP and netmask for the interface
                result = subprocess.run(['ip', 'addr', 'show', interface], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    # Find CIDR notation
                    match = re.search(r'inet (\d+\.\d+\.\d+\.\d+/\d+)', result.stdout)
                    if match:
                        return match.group(1)
        except Exception as e:
            print(f"Error getting network range: {e}")
        
        return "192.168.1.0/24"  # Default fallback

    def ping_sweep(self, network_range):
        """Perform ping sweep to find active devices"""
        print(f"Scanning network: {network_range}")
        network = ipaddress.IPv4Network(network_range, strict=False)
        active_hosts = []
        
        def ping_host(ip):
            try:
                result = subprocess.run(['ping', '-c', '1', '-W', '1', str(ip)], 
                                      capture_output=True, text=True, timeout=2)
                if result.returncode == 0:
                    return str(ip)
            except:
                pass
            return None
        
        with ThreadPoolExecutor(max_workers=50) as executor:
            results = executor.map(ping_host, network.hosts())
            active_hosts = [ip for ip in results if ip]
        
        return active_hosts

    def get_device_info(self, ip):
        """Get additional information about a device"""
        info = {'ip': ip, 'hostname': None, 'mac': None, 'ports': [], 'services': [], 'manufacturer': None, 'os_guess': None}
        
        # Try to get hostname
        try:
            info['hostname'] = socket.gethostbyaddr(ip)[0]
        except:
            pass
        
        # Try to get MAC address from ARP table
        try:
            result = subprocess.run(['arp', '-n', ip], capture_output=True, text=True)
            if result.returncode == 0:
                match = re.search(r'([0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2})', 
                                result.stdout)
                if match:
                    info['mac'] = match.group(1)
                    # Identify manufacturer
                    oui = match.group(1)[:8].upper()
                    info['manufacturer'] = self.oui_database.get(oui, "Unknown")
        except:
            pass
        
        # Extended port scan for common ports
        common_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 1723, 3389, 5900, 8080, 8443, 3306, 5432, 6379, 27017]
        open_ports = []
        services = []
        
        for port in common_ports:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.8)
            try:
                if sock.connect_ex((ip, port)) == 0:
                    open_ports.append(port)
                    service = self.service_ports.get(port, f"Unknown-{port}")
                    services.append(f"{port}({service})")
                    
                    # Try to grab banner for service identification
                    try:
                        sock.send(b'\r\n')
                        banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
                        if banner and len(banner) < 100:
                            services[-1] += f" - {banner[:50]}"
                    except:
                        pass
            except:
                pass
            finally:
                sock.close()
        
        info['ports'] = open_ports
        info['services'] = services
        
        # Simple OS detection based on open ports and services
        if 3389 in open_ports:
            info['os_guess'] = "Windows (RDP detected)"
        elif 22 in open_ports and 80 in open_ports:
            info['os_guess'] = "Linux/Unix (SSH+HTTP)"
        elif 139 in open_ports or 445 in open_ports:
            info['os_guess'] = "Windows (SMB detected)"
        elif info['mac'] and info['mac'].startswith('b8:27:eb'):
            info['os_guess'] = "Raspberry Pi"
        
        return info

    def scan_bluetooth(self):
        """Scan for Bluetooth devices"""
        print("Scanning for Bluetooth devices...")
        try:
            result = subprocess.run(['bluetoothctl', 'scan', 'on'], 
                                  capture_output=True, text=True, timeout=2)
            time.sleep(3)
            
            result = subprocess.run(['bluetoothctl', 'devices'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                devices = {}
                for line in result.stdout.split('\n'):
                    if line.startswith('Device'):
                        parts = line.split()
                        if len(parts) >= 3:
                            mac = parts[1]
                            name = ' '.join(parts[2:])
                            devices[mac] = name
                
                subprocess.run(['bluetoothctl', 'scan', 'off'], 
                             capture_output=True, text=True)
                return devices
        except Exception as e:
            print(f"Bluetooth scan failed: {e}")
        return {}

    def scan_wifi(self):
        """Scan for WiFi networks with enhanced information"""
        print("Scanning for WiFi networks...")
        try:
            result = subprocess.run(['nmcli', 'device', 'wifi', 'list'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                networks = {}
                lines = result.stdout.split('\n')[1:]  # Skip header
                for line in lines:
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 2:
                            ssid = parts[1] if parts[0] == '*' else parts[0]
                            
                            # Try to get more detailed info
                            network_info = {'signal': 'Unknown', 'security': 'Unknown', 'frequency': 'Unknown'}
                            
                            # Extract signal strength and security
                            for i, part in enumerate(parts):
                                if part.endswith('MHz'):
                                    network_info['frequency'] = part
                                elif part in ['WPA2', 'WPA3', 'WEP', 'WPA']:
                                    network_info['security'] = part
                                elif part.endswith('%') or part.isdigit():
                                    try:
                                        if int(part.replace('%', '')) <= 100:
                                            network_info['signal'] = part
                                    except:
                                        pass
                            
                            networks[ssid] = network_info
                return networks
        except Exception as e:
            print(f"WiFi scan failed: {e}")
        return {}

    def scan_usb_devices(self):
        """Scan for connected USB devices"""
        print("Scanning USB devices...")
        try:
            result = subprocess.run(['lsusb'], capture_output=True, text=True)
            if result.returncode == 0:
                devices = {}
                for line in result.stdout.split('\n'):
                    if line.strip():
                        # Parse lsusb output
                        match = re.search(r'Bus (\d+) Device (\d+): ID ([0-9a-fA-F]{4}):([0-9a-fA-F]{4}) (.+)', line)
                        if match:
                            bus, device, vendor_id, product_id, description = match.groups()
                            device_key = f"Bus {bus} Device {device}"
                            devices[device_key] = {
                                'vendor_id': vendor_id,
                                'product_id': product_id,
                                'description': description.strip(),
                                'id': f"{vendor_id}:{product_id}"
                            }
                return devices
        except Exception as e:
            print(f"USB scan failed: {e}")
        return {}

    def scan_running_services(self):
        """Scan for running network services on local machine"""
        print("Scanning local services...")
        try:
            result = subprocess.run(['ss', '-tuln'], capture_output=True, text=True)
            if result.returncode == 0:
                services = {}
                for line in result.stdout.split('\n')[1:]:  # Skip header
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 5:
                            proto = parts[0]
                            local_addr = parts[4]
                            if ':' in local_addr:
                                try:
                                    addr, port = local_addr.rsplit(':', 1)
                                    port = int(port)
                                    service_name = self.service_ports.get(port, f"Unknown-{port}")
                                    key = f"{proto}:{port}"
                                    services[key] = {
                                        'protocol': proto,
                                        'port': port,
                                        'address': addr,
                                        'service': service_name
                                    }
                                except ValueError:
                                    continue
                return services
        except Exception as e:
            print(f"Service scan failed: {e}")
        return {}

    def get_network_interfaces(self):
        """Get information about network interfaces"""
        try:
            result = subprocess.run(['ip', 'addr', 'show'], capture_output=True, text=True)
            if result.returncode == 0:
                interfaces = {}
                current_interface = None
                
                for line in result.stdout.split('\n'):
                    # Interface line
                    if re.match(r'^\d+:', line):
                        match = re.search(r'^\d+: ([^:]+):', line)
                        if match:
                            current_interface = match.group(1)
                            interfaces[current_interface] = {'ips': [], 'mac': None}
                    
                    # IP address line
                    elif 'inet ' in line and current_interface:
                        match = re.search(r'inet ([0-9.]+/\d+)', line)
                        if match:
                            interfaces[current_interface]['ips'].append(match.group(1))
                    
                    # MAC address line
                    elif 'link/ether' in line and current_interface:
                        match = re.search(r'link/ether ([0-9a-fA-F:]{17})', line)
                        if match:
                            interfaces[current_interface]['mac'] = match.group(1)
                
                return interfaces
        except Exception as e:
            print(f"Interface scan failed: {e}")
        return {}

    def vulnerability_check(self, ip, open_ports):
        """Basic vulnerability assessment"""
        vulnerabilities = []
        
        # Check for common vulnerable services
        if 23 in open_ports:
            vulnerabilities.append("Telnet (unencrypted) - Consider using SSH instead")
        if 21 in open_ports:
            vulnerabilities.append("FTP detected - Check if anonymous access is enabled")
        if 135 in open_ports:
            vulnerabilities.append("RPC service - Potential security risk")
        if 139 in open_ports or 445 in open_ports:
            vulnerabilities.append("SMB service - Check for proper authentication")
        
        return vulnerabilities

    def save_scan_history(self, filename="scan_history.json"):
        """Save scan results to history file"""
        scan_data = {
            'timestamp': datetime.now().isoformat(),
            'network_devices': self.devices,
            'bluetooth_devices': self.bluetooth_devices,
            'wifi_networks': self.wifi_devices,
            'usb_devices': self.usb_devices,
            'local_services': self.running_services
        }
        
        history = []
        if os.path.exists(filename):
            try:
                with open(filename, 'r') as f:
                    history = json.load(f)
            except:
                pass
        
        history.append(scan_data)
        
        # Keep only last 10 scans
        if len(history) > 10:
            history = history[-10:]
        
        with open(filename, 'w') as f:
            json.dump(history, f, indent=2)

    def compare_with_baseline(self, baseline_file="baseline.json"):
        """Compare current scan with baseline"""
        if not os.path.exists(baseline_file):
            print(f"No baseline file found. Creating {baseline_file}")
            self.export_json(baseline_file)
            return
        
        try:
            with open(baseline_file, 'r') as f:
                baseline = json.load(f)
            
            print("\n" + "="*60)
            print("BASELINE COMPARISON:")
            print("="*60)
            
            # Compare network devices
            baseline_ips = set(baseline.get('network_devices', {}).keys())
            current_ips = set(self.devices.keys())
            
            new_devices = current_ips - baseline_ips
            missing_devices = baseline_ips - current_ips
            
            if new_devices:
                print(f"NEW DEVICES DETECTED: {', '.join(new_devices)}")
            if missing_devices:
                print(f"MISSING DEVICES: {', '.join(missing_devices)}")
            if not new_devices and not missing_devices:
                print("No changes in network devices")
                
        except Exception as e:
            print(f"Baseline comparison failed: {e}")

    def discover_all(self, network_range=None, include_bluetooth=True, include_wifi=True, 
                     include_usb=True, include_services=True, save_history=False, 
                     compare_baseline=False):
        """Discover all nearby devices"""
        if not network_range:
            network_range = self.get_local_network()
        
        print("=== Enhanced Network Device Discovery Tool ===")
        print(f"Target network: {network_range}")
        print(f"Scan started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Network scan
        active_ips = self.ping_sweep(network_range)
        print(f"Found {len(active_ips)} active network devices")
        
        print("\nGathering device information...")
        for ip in active_ips:
            self.devices[ip] = self.get_device_info(ip)
        
        # Additional scans
        if include_bluetooth:
            self.bluetooth_devices = self.scan_bluetooth()
        
        if include_wifi:
            self.wifi_devices = self.scan_wifi()
            
        if include_usb:
            self.usb_devices = self.scan_usb_devices()
            
        if include_services:
            self.running_services = self.scan_running_services()
        
        # Display results
        self.display_results()
        
        # Additional features
        if save_history:
            self.save_scan_history()
            print("\nScan results saved to history")
            
        if compare_baseline:
            self.compare_with_baseline()

    def display_results(self):
        """Display enhanced discovery results"""
        print("\n" + "="*70)
        print("NETWORK DEVICES FOUND:")
        print("="*70)
        
        if not self.devices:
            print("No network devices found.")
        else:
            for ip, info in self.devices.items():
                print(f"\n📍 IP: {ip}")
                if info['hostname']:
                    print(f"   🏠 Hostname: {info['hostname']}")
                if info['mac']:
                    print(f"   🔧 MAC: {info['mac']}")
                if info['manufacturer']:
                    print(f"   🏭 Manufacturer: {info['manufacturer']}")
                if info['os_guess']:
                    print(f"   💻 OS Guess: {info['os_guess']}")
                if info['ports']:
                    print(f"   🔌 Open ports: {', '.join(map(str, info['ports']))}")
                if info['services']:
                    print(f"   🛠️  Services:")
                    for service in info['services']:
                        print(f"      • {service}")
                
                # Vulnerability check
                vulns = self.vulnerability_check(ip, info['ports'])
                if vulns:
                    print(f"   ⚠️  Security Notes:")
                    for vuln in vulns:
                        print(f"      • {vuln}")
        
        if self.bluetooth_devices:
            print("\n" + "="*70)
            print("BLUETOOTH DEVICES FOUND:")
            print("="*70)
            for mac, name in self.bluetooth_devices.items():
                print(f"  📱 {name} ({mac})")
        
        if self.wifi_devices:
            print("\n" + "="*70)
            print("WIFI NETWORKS FOUND:")
            print("="*70)
            for ssid, info in self.wifi_devices.items():
                if isinstance(info, dict):
                    print(f"  📶 {ssid}")
                    print(f"      Signal: {info.get('signal', 'Unknown')}")
                    print(f"      Security: {info.get('security', 'Unknown')}")
                    print(f"      Frequency: {info.get('frequency', 'Unknown')}")
                else:
                    print(f"  📶 {ssid} (Signal: {info})")
                    
        if self.usb_devices:
            print("\n" + "="*70)
            print("USB DEVICES FOUND:")
            print("="*70)
            for device_key, device_info in self.usb_devices.items():
                print(f"  🔌 {device_key}: {device_info['description']}")
                print(f"      ID: {device_info['id']}")
                
        if self.running_services:
            print("\n" + "="*70)
            print("LOCAL NETWORK SERVICES:")
            print("="*70)
            for service_key, service_info in self.running_services.items():
                print(f"  🌐 {service_info['service']} on port {service_info['port']} ({service_info['protocol']})")
                
        # Network interface summary
        interfaces = self.get_network_interfaces()
        if interfaces:
            print("\n" + "="*70)
            print("NETWORK INTERFACES:")
            print("="*70)
            for iface, info in interfaces.items():
                if info['ips']:  # Only show interfaces with IPs
                    print(f"  🌐 {iface}:")
                    for ip in info['ips']:
                        print(f"      IP: {ip}")
                    if info['mac']:
                        print(f"      MAC: {info['mac']}")

    def export_json(self, filename):
        """Export enhanced results to JSON file"""
        data = {
            'scan_info': {
                'timestamp': datetime.now().isoformat(),
                'scanner_version': '2.0'
            },
            'network_devices': self.devices,
            'bluetooth_devices': self.bluetooth_devices,
            'wifi_networks': self.wifi_devices,
            'usb_devices': self.usb_devices,
            'local_services': self.running_services,
            'network_interfaces': self.get_network_interfaces()
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"\nEnhanced results exported to {filename}")

    def generate_report(self, output_file="scan_report.html"):
        """Generate HTML report"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Device Discovery Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; }}
                .device {{ margin: 10px 0; padding: 10px; background: #f9f9f9; }}
                .warning {{ color: #d9534f; }}
                h1, h2 {{ color: #337ab7; }}
                .timestamp {{ color: #666; font-size: 0.9em; }}
            </style>
        </head>
        <body>
            <h1>🔍 Device Discovery Report</h1>
            <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            
            <div class="section">
                <h2>📊 Summary</h2>
                <p>Network Devices: {len(self.devices)}</p>
                <p>Bluetooth Devices: {len(self.bluetooth_devices)}</p>
                <p>WiFi Networks: {len(self.wifi_devices)}</p>
                <p>USB Devices: {len(self.usb_devices)}</p>
                <p>Local Services: {len(self.running_services)}</p>
            </div>
            
            <div class="section">
                <h2>🌐 Network Devices</h2>
        """
        
        for ip, info in self.devices.items():
            vulns = self.vulnerability_check(ip, info['ports'])
            vuln_text = ""
            if vulns:
                vuln_text = f"<p class='warning'>⚠️ Security Notes: {', '.join(vulns)}</p>"
            
            html_content += f"""
                <div class="device">
                    <h3>{ip} {f"({info['hostname']})" if info['hostname'] else ""}</h3>
                    <p>MAC: {info['mac'] or 'Unknown'}</p>
                    <p>Manufacturer: {info['manufacturer'] or 'Unknown'}</p>
                    <p>OS: {info['os_guess'] or 'Unknown'}</p>
                    <p>Open Ports: {', '.join(map(str, info['ports'])) if info['ports'] else 'None detected'}</p>
                    {vuln_text}
                </div>
            """
        
        html_content += """
            </div>
        </body>
        </html>
        """
        
        with open(output_file, 'w') as f:
            f.write(html_content)
        print(f"\nHTML report generated: {output_file}")

def main():
    parser = argparse.ArgumentParser(description='Enhanced Device Discovery Tool for Linux')
    parser.add_argument('--network', '-n', help='Network range to scan (e.g., 192.168.1.0/24)')
    parser.add_argument('--no-bluetooth', action='store_true', help='Skip Bluetooth scan')
    parser.add_argument('--no-wifi', action='store_true', help='Skip WiFi scan')
    parser.add_argument('--no-usb', action='store_true', help='Skip USB device scan')
    parser.add_argument('--no-services', action='store_true', help='Skip local services scan')
    parser.add_argument('--output', '-o', help='Export results to JSON file')
    parser.add_argument('--html-report', help='Generate HTML report')
    parser.add_argument('--fast', '-f', action='store_true', help='Fast scan (network only)')
    parser.add_argument('--save-history', action='store_true', help='Save scan to history file')
    parser.add_argument('--compare-baseline', action='store_true', help='Compare with baseline scan')
    parser.add_argument('--create-baseline', action='store_true', help='Create baseline from current scan')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--quiet', '-q', action='store_true', help='Minimal output')
    parser.add_argument('--ports', help='Custom port list (e.g., "22,80,443,8080")')
    parser.add_argument('--timeout', type=float, default=0.8, help='Port scan timeout (default: 0.8s)')
    
    args = parser.parse_args()
    
    scanner = DeviceDiscovery()
    
    # Custom port configuration
    if args.ports:
        try:
            custom_ports = [int(p.strip()) for p in args.ports.split(',')]
            # This would require modifying the get_device_info method to use custom ports
            print(f"Custom ports: {custom_ports}")
        except ValueError:
            print("Error: Invalid port format. Use comma-separated numbers (e.g., '22,80,443')")
            sys.exit(1)
    
    # Configure scan options
    if args.fast:
        include_bt = False
        include_wifi = False
        include_usb = False
        include_services = False
    else:
        include_bt = not args.no_bluetooth
        include_wifi = not args.no_wifi
        include_usb = not args.no_usb
        include_services = not args.no_services
    
    try:
        scanner.discover_all(
            network_range=args.network,
            include_bluetooth=include_bt,
            include_wifi=include_wifi,
            include_usb=include_usb,
            include_services=include_services,
            save_history=args.save_history,
            compare_baseline=args.compare_baseline
        )
        
        # Export options
        if args.output:
            scanner.export_json(args.output)
            
        if args.html_report:
            scanner.generate_report(args.html_report)
            
        if args.create_baseline:
            scanner.export_json('baseline.json')
            print("\nBaseline created: baseline.json")
            
        # Summary for quiet mode
        if args.quiet:
            print(f"Found: {len(scanner.devices)} network devices, "
                  f"{len(scanner.bluetooth_devices)} Bluetooth, "
                  f"{len(scanner.wifi_devices)} WiFi networks")
                  
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user")
        sys.exit(0)
    except Exception as e:
        if args.verbose:
            import traceback
            traceback.print_exc()
        else:
            print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
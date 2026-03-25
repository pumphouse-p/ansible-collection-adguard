# Ansible Collection - pumphouse_p.adguard

Ansible collection for managing [AdGuard DNS](https://adguard-dns.io) - a privacy-focused DNS service with ad blocking, parental controls, and advanced filtering capabilities.

## Overview

This collection provides modules to automate the management of AdGuard DNS infrastructure through its public API. Manage devices, DNS profiles, filtering rules, dedicated IP addresses, and more - all through declarative Ansible playbooks.

## Table of Contents

- [Requirements](#requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Available Modules](#available-modules)
- [Authentication](#authentication)
- [Usage Examples](#usage-examples)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

## Requirements

- **Ansible**: 2.9 or higher
- **Python**: 3.6 or higher
- **AdGuard DNS Account**: Free or paid account at [adguard-dns.io](https://adguard-dns.io)
- **API Key**: Generated from your AdGuard DNS account settings

## Installation

### From Ansible Galaxy (Recommended)

```bash
ansible-galaxy collection install pumphouse_p.adguard
```

### From Source

```bash
git clone https://github.com/pumphouse-p/pumphouse_p.adguard.git
cd pumphouse_p.adguard
ansible-galaxy collection build
ansible-galaxy collection install pumphouse_p-adguard-*.tar.gz
```

## Quick Start

1. **Set up authentication:**
   ```bash
   export ADGUARD_API_KEY="your-api-key-here"
   ```

2. **Test your connection:**
   ```bash
   ansible-playbook docs/examples/test_api.yml
   ```

3. **Create your first device:**
   ```yaml
   - name: Create iPhone device
     pumphouse_p.adguard.adguard_dns_device:
       api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
       name: "My iPhone"
       device_type: IOS
       dns_server_id: "your-default-server-id"
       state: present
     register: device

   - name: Show DNS configuration
     debug:
       var: device.device.dns_addresses
   ```

## Available Modules

### Management Modules

| Module | Description |
|--------|-------------|
| **adguard_dns_device** | Create, update, and delete devices |
| **adguard_dns_server** | Manage DNS servers (profiles) |
| **adguard_dns_device_settings** | Configure device-specific settings |
| **adguard_dns_server_settings** | Configure DNS server filtering and protection |
| **adguard_dns_ipv4** | Manage dedicated IPv4 addresses |

### Information Modules

| Module | Description |
|--------|-------------|
| **adguard_dns_account_info** | Retrieve account limits and usage statistics |
| **adguard_dns_filter_lists_info** | Get available filter lists |
| **adguard_dns_web_services_info** | Get blockable web services |

## Authentication

All modules require an API key. You can provide it in three ways:

### 1. Environment Variable (Recommended)

```bash
export ADGUARD_API_KEY="your-api-key-here"
```

Then in your playbook:
```yaml
- name: Example task
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
    # ... other parameters
```

### 2. Direct Parameter

```yaml
- name: Example task
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "your-api-key-here"
    # ... other parameters
```

### 3. Ansible Vault (Most Secure)

```bash
# Create encrypted variable
ansible-vault encrypt_string 'your-api-key-here' --name 'adguard_api_key'
```

Then in your playbook:
```yaml
- name: Example task
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ adguard_api_key }}"
    # ... other parameters
```

## Usage Examples

### Create and Configure DNS Profiles

```yaml
- name: Create family DNS profile with parental controls
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Create profile
      pumphouse_p.adguard.adguard_dns_server:
        api_key: "{{ adguard_api_key }}"
        name: "Family Profile"
        state: present
      register: family_profile

    - name: Enable parental controls
      pumphouse_p.adguard.adguard_dns_server_settings:
        api_key: "{{ adguard_api_key }}"
        dns_server_id: "{{ family_profile.dns_server_id }}"
        protection_enabled: true
        parental_enabled: true
        block_adult_websites: true
        safe_search_enabled: true
        youtube_safe_search_enabled: true
```

### Manage Devices

```yaml
- name: Create and configure devices
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Create iPhone device
      pumphouse_p.adguard.adguard_dns_device:
        api_key: "{{ adguard_api_key }}"
        name: "Family iPhone"
        device_type: IOS
        dns_server_id: "{{ family_profile.dns_server_id }}"
        state: present
      register: iphone

    - name: Enable protection
      pumphouse_p.adguard.adguard_dns_device_settings:
        api_key: "{{ adguard_api_key }}"
        device_id: "{{ iphone.device_id }}"
        protection_enabled: true
```

### Enable Custom Filters

```yaml
- name: Configure DNS filtering
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Enable AdGuard DNS filter and custom rules
      pumphouse_p.adguard.adguard_dns_server_settings:
        api_key: "{{ adguard_api_key }}"
        dns_server_id: "{{ dns_server_id }}"
        filter_lists_enabled: true
        filter_lists:
          - filter_id: "adguard_dns_filter"
            enabled: true
          - filter_id: "adaway"
            enabled: true
        user_rules_enabled: true
        user_rules:
          - "||ads.example.com^"
          - "@@||allowed.example.com^"
```

### Block Web Services

```yaml
- name: Block social media services
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Block TikTok and Instagram
      pumphouse_p.adguard.adguard_dns_server_settings:
        api_key: "{{ adguard_api_key }}"
        dns_server_id: "{{ dns_server_id }}"
        parental_enabled: true
        blocked_services:
          - id: "tiktok"
            enabled: true
          - id: "instagram"
            enabled: true
          - id: "snapchat"
            enabled: true
```

### Manage Dedicated IPv4 Addresses

```yaml
- name: Setup dedicated IPv4 for router
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Allocate dedicated IPv4
      pumphouse_p.adguard.adguard_dns_ipv4:
        api_key: "{{ adguard_api_key }}"
        state: allocated
      register: dedicated_ip

    - name: Link IPv4 to router device
      pumphouse_p.adguard.adguard_dns_ipv4:
        api_key: "{{ adguard_api_key }}"
        state: linked
        ip: "{{ dedicated_ip.ipv4.ip }}"
        device_id: "{{ router_device_id }}"
```

### Get Account Information

```yaml
- name: Check account limits
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Get account info
      pumphouse_p.adguard.adguard_dns_account_info:
        api_key: "{{ adguard_api_key }}"
      register: account

    - name: Display usage
      debug:
        msg: "Using {{ account.limits.devices.used }} of {{ account.limits.devices.limit }} devices"

    - name: Fail if device limit reached
      fail:
        msg: "Device limit reached!"
      when: account.limits.devices.used >= account.limits.devices.limit
```

## Documentation

### Module Documentation

View detailed documentation for each module:

```bash
# Device management
ansible-doc pumphouse_p.adguard.adguard_dns_device
ansible-doc pumphouse_p.adguard.adguard_dns_device_settings

# DNS server management
ansible-doc pumphouse_p.adguard.adguard_dns_server
ansible-doc pumphouse_p.adguard.adguard_dns_server_settings

# IPv4 management
ansible-doc pumphouse_p.adguard.adguard_dns_ipv4

# Information modules
ansible-doc pumphouse_p.adguard.adguard_dns_account_info
ansible-doc pumphouse_p.adguard.adguard_dns_filter_lists_info
ansible-doc pumphouse_p.adguard.adguard_dns_web_services_info
```

### Example Playbooks

See the `docs/examples/` directory for complete example playbooks:

- **[test_api.yml](docs/examples/test_api.yml)** - Test API connectivity and credentials
- **[simple_device_management.yml](docs/examples/simple_device_management.yml)** - Basic device operations
- **[dns_profile_management.yml](docs/examples/dns_profile_management.yml)** - Create profiles for different use cases
- **[complete_setup.yml](docs/examples/complete_setup.yml)** - Comprehensive end-to-end setup
- **[README.md](docs/examples/README.md)** - Detailed examples documentation

### Running Examples

```bash
# Test API connection
ansible-playbook docs/examples/test_api.yml

# Preview changes with check mode
ansible-playbook docs/examples/complete_setup.yml --check

# Run with verbosity
ansible-playbook docs/examples/complete_setup.yml -v
```

## Features

- ✅ **Complete API Coverage** - All major AdGuard DNS API endpoints
- ✅ **Idempotent Operations** - Safe to run multiple times
- ✅ **Check Mode Support** - Preview changes before applying
- ✅ **Comprehensive Documentation** - Inline docs and examples
- ✅ **Error Handling** - Clear error messages and validation
- ✅ **Flexible Authentication** - Multiple ways to provide credentials
- ✅ **Device Management** - Support for all device types (iOS, Android, Windows, Mac, Linux, Router, Smart TV, Game Console)
- ✅ **Advanced Filtering** - Parental controls, safe browsing, custom rules
- ✅ **Service Blocking** - Block 150+ popular web services
- ✅ **Filter Lists** - Enable/disable from 25+ available filter lists
- ✅ **Dedicated IPs** - Manage dedicated IPv4 addresses

## Common Use Cases

### Home Network Management
- Create separate profiles for family members (kids, teens, adults)
- Block inappropriate content with parental controls
- Enable safe search across all devices
- Block time-wasting services during work/school hours

### Business/Organization
- Create secure profiles for employee devices
- Block malicious domains and newly registered domains
- Add custom filtering rules for company policies
- Monitor usage with account limits

### Privacy-Focused Setup
- Block ads and trackers at the DNS level
- Disable logging and IP tracking
- Use encrypted DNS (DoH, DoT, DoQ)
- Manage dedicated IP addresses

### IoT Device Protection
- Create dedicated profiles for IoT devices
- Block tracking and telemetry domains
- Isolate smart home devices with dedicated IPs
- Apply different rules for different device types

## Supported Device Types

- `WINDOWS` - Windows PCs and tablets
- `ANDROID` - Android phones and tablets
- `MAC` - macOS devices
- `IOS` - iPhones and iPads
- `LINUX` - Linux computers and servers
- `ROUTER` - Network routers
- `SMART_TV` - Smart TVs
- `GAME_CONSOLE` - Gaming consoles
- `UNKNOWN` - Other devices

## Tips and Best Practices

1. **Use Check Mode** - Always test with `--check` before applying changes
2. **Secure API Keys** - Use Ansible Vault or environment variables
3. **Check Limits First** - Use `adguard_dns_account_info` before creating resources
4. **Register Results** - Capture device IDs and DNS URLs for documentation
5. **Use Tags** - Tag your playbook tasks for selective execution
6. **Version Control** - Store playbooks in git, exclude vault files
7. **Test Connectivity** - Run `test_api.yml` before making changes
8. **Document DNS URLs** - Save device DNS addresses for device configuration

## Troubleshooting

### API Connection Issues

```bash
# Test API key
ansible-playbook docs/examples/test_api.yml

# Check with verbose output
ansible-playbook your-playbook.yml -vvv
```

### Common Errors

- **"api_key is required"** - Set `ADGUARD_API_KEY` environment variable
- **"Device limit reached"** - Check account limits with `adguard_dns_account_info`
- **"Cannot delete default DNS server"** - The default server is protected
- **"IPv4 already linked"** - Unlink first, then link to new device

### Getting Help

- Check module documentation: `ansible-doc pumphouse_p.adguard.<module_name>`
- Review examples in `docs/examples/`
- Open an issue: [GitHub Issues](https://github.com/pumphouse-p/pumphouse_p.adguard/issues)
- AdGuard DNS API docs: [api.adguard-dns.io](https://api.adguard-dns.io/static/api/API.html)

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

GNU General Public License v3.0 or later

See [LICENSE](LICENSE) for the full license text.

## Author

**Devin Parrish** ([@pumphouse-p](https://github.com/pumphouse-p))

## Links

- **Collection Repository**: [github.com/pumphouse-p/pumphouse_p.adguard](https://github.com/pumphouse-p/pumphouse_p.adguard)
- **AdGuard DNS**: [adguard-dns.io](https://adguard-dns.io)
- **API Documentation**: [api.adguard-dns.io](https://api.adguard-dns.io/static/api/API.html)
- **Ansible Galaxy**: [galaxy.ansible.com/pumphouse_p/adguard](https://galaxy.ansible.com/pumphouse_p/adguard)

## Changelog

### Version 1.0.0 (2026-03-25)

- Initial release
- Full AdGuard DNS API support
- 8 modules for complete infrastructure management
- Comprehensive documentation and examples
- Check mode and idempotent operations support

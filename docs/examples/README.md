# AdGuard DNS Ansible Module Examples

This directory contains example playbooks demonstrating how to use the AdGuard DNS Ansible modules.

## Prerequisites

1. **AdGuard DNS Account**: Sign up at [https://adguard-dns.io](https://adguard-dns.io)
2. **API Key**: Generate an API key from your AdGuard DNS account settings
3. **Ansible Collection**: Install this collection

## Authentication

All modules require an API key. You can provide it in three ways:

1. **Environment variable** (recommended):
   ```bash
   export ADGUARD_API_KEY="your-api-key-here"
   ```

2. **Direct parameter**:
   ```yaml
   - name: Example task
     pumphouse_p.adguard.adguard_dns_device:
       api_key: "your-api-key-here"
       # ... other parameters
   ```

3. **Ansible vault**:
   ```yaml
   - name: Example task
     pumphouse_p.adguard.adguard_dns_device:
       api_key: "{{ adguard_api_key }}"
       # ... other parameters
   ```

## Available Modules

### Management Modules

- **adguard_dns_device** - Manage devices (create, update, delete)
- **adguard_dns_server** - Manage DNS servers/profiles
- **adguard_dns_device_settings** - Configure device-specific settings
- **adguard_dns_server_settings** - Configure DNS server settings
- **adguard_dns_ipv4** - Manage dedicated IPv4 addresses

### Information Modules

- **adguard_dns_account_info** - Get account limits and usage
- **adguard_dns_filter_lists_info** - Get available filter lists
- **adguard_dns_web_services_info** - Get blockable web services

## Quick Start Examples

### 1. Create a Device

```yaml
- name: Create an iPhone device
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
    name: "My iPhone"
    device_type: IOS
    dns_server_id: "default-server-id"
    state: present
  register: device

- name: Show DNS configuration
  ansible.builtin.debug:
    var: device.device.dns_addresses
```

### 2. Create and Configure a DNS Profile

```yaml
- name: Create family DNS profile
  pumphouse_p.adguard.adguard_dns_server:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
    name: "Family Profile"
    state: present
  register: profile

- name: Enable parental controls
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
    dns_server_id: "{{ profile.dns_server_id }}"
    protection_enabled: true
    parental_enabled: true
    block_adult_websites: true
    safe_search_enabled: true
```

### 3. Enable Custom Filters

```yaml
- name: Get available filters
  pumphouse_p.adguard.adguard_dns_filter_lists_info:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
  register: filters

- name: Enable AdGuard DNS filter
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
    dns_server_id: "your-server-id"
    filter_lists_enabled: true
    filter_lists:
      - filter_id: "adguard_dns_filter"
        enabled: true
```

### 4. Block Social Media Services

```yaml
- name: Get available services
  pumphouse_p.adguard.adguard_dns_web_services_info:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
  register: services

- name: Block TikTok and Instagram
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
    dns_server_id: "your-server-id"
    parental_enabled: true
    blocked_services:
      - id: "tiktok"
        enabled: true
      - id: "instagram"
        enabled: true
```

### 5. Check Account Limits

```yaml
- name: Check account limits
  pumphouse_p.adguard.adguard_dns_account_info:
    api_key: "{{ lookup('env', 'ADGUARD_API_KEY') }}"
  register: account

- name: Display device usage
  ansible.builtin.debug:
    msg: "Using {{ account.limits.devices.used }} of {{ account.limits.devices.limit }} devices"
```

## Complete Example

See [complete_setup.yml](./complete_setup.yml) for a comprehensive example that demonstrates:

- Creating multiple DNS profiles
- Configuring parental controls and safe browsing
- Creating devices for different platforms
- Allocating and linking dedicated IPv4 addresses
- Enabling custom filters and blocking services

## Running the Examples

```bash
# Set your API key
export ADGUARD_API_KEY="your-api-key-here"

# Run the complete setup example
ansible-playbook complete_setup.yml

# Run with check mode to see what would change
ansible-playbook complete_setup.yml --check

# Run with increased verbosity
ansible-playbook complete_setup.yml -v
```

## Module Documentation

For detailed module documentation, use:

```bash
ansible-doc pumphouse_p.adguard.adguard_dns_device
ansible-doc pumphouse_p.adguard.adguard_dns_server
ansible-doc pumphouse_p.adguard.adguard_dns_server_settings
# ... etc
```

## Tips

1. **Use check mode** to preview changes before applying them
2. **Store API keys securely** using Ansible Vault or environment variables
3. **Check account limits** before creating resources to avoid hitting limits
4. **Use tags** in playbooks to run specific tasks
5. **Register results** to capture device IDs and DNS URLs for documentation

## Resources

- [AdGuard DNS API Documentation](https://api.adguard-dns.io/static/api/API.html)
- [AdGuard DNS Website](https://adguard-dns.io)
- [Collection Repository](https://github.com/pumphouse-p/pumphouse_p.adguard)

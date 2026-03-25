# AdGuard Home Ansible Module Examples

This directory contains example playbooks demonstrating how to use the AdGuard Home Ansible modules.

## Prerequisites

1. **AdGuard Home**: Running instance (self-hosted)
2. **Admin Credentials**: Username and password from initial setup
3. **Ansible Collection**: This collection installed

## Installation

### Install AdGuard Home

```bash
# Linux/macOS Quick Install
curl -s -S -L https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/scripts/install.sh | sh -s -- -v

# Docker
docker run --name adguardhome \
  -v /path/to/workdir:/opt/adguardhome/work \
  -v /path/to/confdir:/opt/adguardhome/conf \
  -p 53:53/tcp -p 53:53/udp \
  -p 3000:3000/tcp \
  --restart unless-stopped \
  adguard/adguardhome
```

### Complete Initial Setup

1. Open `http://localhost:3000` (or your server's IP)
2. Follow the setup wizard
3. Create admin username and password
4. Save your credentials!

## Authentication

AdGuard Home uses **basic authentication** (username and password), not API keys.

### Method 1: Environment Variables (Recommended)

```bash
export ADGUARD_USERNAME="admin"
export ADGUARD_PASSWORD="your-password"
export ADGUARD_URL="http://192.168.1.1:3000"
```

### Method 2: Direct in Playbook

```yaml
- name: Example task
  pumphouse_p.adguard.adguard_home_client:
    username: "admin"
    password: "your-password"
    url: "http://192.168.1.1:3000"
    # ... other parameters
```

### Method 3: Ansible Vault

```bash
# Create encrypted variables
ansible-vault create group_vars/all/vault.yml

# Add credentials:
vault_adguard_username: admin
vault_adguard_password: your-password
vault_adguard_url: http://192.168.1.1:3000
```

## Available Examples

### 1. Test Connection

**File**: [adguard_home_test.yml](./adguard_home_test.yml)

Tests your connection and displays AdGuard Home status and statistics.

```bash
ansible-playbook adguard_home_test.yml
```

### 2. Complete Setup

**File**: [adguard_home_complete_setup.yml](./adguard_home_complete_setup.yml)

Comprehensive example demonstrating:
- Enabling protection features
- Setting custom filtering rules
- Creating clients with different settings
- Configuring DNS rewrites

```bash
ansible-playbook adguard_home_complete_setup.yml
```

## Quick Examples

### Enable Protection Features

```yaml
- name: Enable all protection
  pumphouse_p.adguard.adguard_home_protection:
    username: "{{ adguard_username }}"
    password: "{{ adguard_password }}"
    url: "{{ adguard_url }}"
    parental_enabled: true
    safebrowsing_enabled: true
    safesearch_enabled: true
```

### Add Filtering Rules

```yaml
- name: Set custom rules
  pumphouse_p.adguard.adguard_home_filtering:
    username: "{{ adguard_username }}"
    password: "{{ adguard_password }}"
    url: "{{ adguard_url }}"
    enabled: true
    rules:
      - "||ads.example.com^"
      - "||tracking.example.net^"
      - "@@||allowed.example.com^"
```

### Create a Client

```yaml
- name: Create kids device
  pumphouse_p.adguard.adguard_home_client:
    username: "{{ adguard_username }}"
    password: "{{ adguard_password }}"
    url: "{{ adguard_url }}"
    name: "Kids iPad"
    ids:
      - "192.168.1.100"
    filtering_enabled: true
    parental_enabled: true
    safesearch_enabled: true
    blocked_services:
      - "tiktok"
      - "instagram"
    state: present
```

### Add DNS Rewrite

```yaml
- name: Add local DNS entry
  pumphouse_p.adguard.adguard_home_rewrite:
    username: "{{ adguard_username }}"
    password: "{{ adguard_password }}"
    url: "{{ adguard_url }}"
    domain: "server.local"
    answer: "192.168.1.10"
    state: present
```

### Get Statistics

```yaml
- name: Get stats
  pumphouse_p.adguard.adguard_home_info:
    username: "{{ adguard_username }}"
    password: "{{ adguard_password }}"
    url: "{{ adguard_url }}"
  register: stats

- name: Display blocked queries
  debug:
    msg: "Blocked: {{ stats.statistics.num_blocked_filtering }}"
```

## Running the Examples

### Basic Execution

```bash
ansible-playbook adguard_home_test.yml
```

### With Check Mode (Dry Run)

```bash
ansible-playbook adguard_home_complete_setup.yml --check
```

### With Verbose Output

```bash
ansible-playbook adguard_home_complete_setup.yml -v
```

### With Extra Verbosity for Debugging

```bash
ansible-playbook adguard_home_complete_setup.yml -vvv
```

## Module Reference

### Management Modules

- **adguard_home_client** - Manage clients (devices) with custom settings
- **adguard_home_filtering** - Manage filtering rules
- **adguard_home_protection** - Configure parental controls, safe browsing, safe search
- **adguard_home_rewrite** - Manage DNS rewrite rules

### Information Modules

- **adguard_home_info** - Get status, statistics, and configuration

## Common Use Cases

### Home Network

```yaml
# Kids device with strict controls
- pumphouse_p.adguard.adguard_home_client:
    name: "Kids iPad"
    ids: ["192.168.1.100"]
    parental_enabled: true
    safesearch_enabled: true
    blocked_services: ["tiktok", "snapchat", "instagram"]

# Guest network with basic filtering
- pumphouse_p.adguard.adguard_home_client:
    name: "Guest WiFi"
    ids: ["192.168.2.0/24"]
    use_global_settings: true
```

### Small Office

```yaml
# Work devices with custom DNS
- pumphouse_p.adguard.adguard_home_client:
    name: "Work Laptop"
    ids: ["192.168.1.101"]
    filtering_enabled: true
    safebrowsing_enabled: true
    upstreams: ["1.1.1.1", "8.8.8.8"]

# Block distracting services
- pumphouse_p.adguard.adguard_home_filtering:
    enabled: true
    rules:
      - "||facebook.com^"
      - "||reddit.com^"
      - "||twitter.com^"
```

### Homelab

```yaml
# DNS rewrites for local services
- pumphouse_p.adguard.adguard_home_rewrite:
    domain: "{{ item.domain }}"
    answer: "{{ item.ip }}"
  loop:
    - { domain: "nas.local", ip: "192.168.1.10" }
    - { domain: "homeassistant.local", ip: "192.168.1.20" }
    - { domain: "jellyfin.local", ip: "192.168.1.30" }
```

## Troubleshooting

### Connection Issues

```bash
# Test connection
ansible-playbook adguard_home_test.yml -vvv

# Check AdGuard Home is running
sudo systemctl status AdGuardHome

# Verify port is open
netstat -tuln | grep 3000
```

### Common Errors

**"Connection refused"**
- AdGuard Home is not running or wrong port
- Check firewall rules
- Verify URL is correct

**"401 Unauthorized"**
- Wrong username or password
- Try logging in via web interface first

**"SSL Error"**
- Using HTTPS with self-signed cert
- Add `validate_certs: false` to module parameters

## Tips

1. **Test First**: Always run `adguard_home_test.yml` before making changes
2. **Use Check Mode**: Run with `--check` to preview changes
3. **Secure Credentials**: Use Ansible Vault for passwords
4. **Tag Tasks**: Use tags for selective execution
5. **Backup Config**: Backup AdGuard Home before automation

## Getting Help

- **Module Docs**: `ansible-doc pumphouse_p.adguard.adguard_home_<module>`
- **Collection README**: See main [README.md](../../README.md)
- **Getting Started**: See [GETTING_STARTED.md](../GETTING_STARTED.md)
- **AdGuard Home Docs**: [github.com/AdguardTeam/AdGuardHome/wiki](https://github.com/AdguardTeam/AdGuardHome/wiki)
- **Issues**: [GitHub Issues](https://github.com/pumphouse-p/pumphouse_p.adguard/issues)

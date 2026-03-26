# Ansible Collection - pumphouse_p.adguard

[![Build and Publish](https://github.com/pumphouse-p/ansible-collection-adguard/workflows/Build%20and%20Publish%20Collection%20to%20Ansible%20Galaxy/badge.svg)](https://github.com/pumphouse-p/ansible-collection-adguard/actions)
[![Test](https://github.com/pumphouse-p/ansible-collection-adguard/workflows/Test%20Collection/badge.svg)](https://github.com/pumphouse-p/ansible-collection-adguard/actions)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Ansible collection for managing [AdGuard Home](https://adguard.com/adguard-home) - a network-wide software for blocking ads and tracking that you self-host on your own server.

## Overview

This collection provides modules to automate the management of AdGuard Home through its REST API. Manage clients, filtering rules, DNS rewrites, protection features, and more - all through declarative Ansible playbooks.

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
- **AdGuard Home**: Running instance (self-hosted)
- **Admin Credentials**: Username and password for your AdGuard Home instance

## Installation

### From Ansible Galaxy (Recommended)

```bash
ansible-galaxy collection install pumphouse_p.adguard
```

### From Source

```bash
git clone https://github.com/pumphouse-p/ansible-collection-adguard.git
cd ansible-collection-adguard
ansible-galaxy collection build
ansible-galaxy collection install pumphouse_p-adguard-*.tar.gz
```

## Quick Start

### 1. Install AdGuard Home

If you haven't already, install AdGuard Home:

```bash
# Linux/macOS
curl -s -S -L https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/scripts/install.sh | sh -s -- -v

# Or use Docker
docker run --name adguardhome \
  -v /path/to/workdir:/opt/adguardhome/work \
  -v /path/to/confdir:/opt/adguardhome/conf \
  -p 53:53/tcp -p 53:53/udp \
  -p 3000:3000/tcp \
  --restart unless-stopped \
  adguard/adguardhome
```

### 2. Set up authentication

```bash
export ADGUARD_USERNAME="admin"
export ADGUARD_PASSWORD="your-password"
export ADGUARD_URL="http://192.168.1.1:3000"
```

### 3. Test your connection

```bash
ansible-playbook docs/examples/adguard_home_test.yml
```

### 4. Create your first client

```yaml
- name: Create client with parental controls
  pumphouse_p.adguard.adguard_home_client:
    username: "{{ lookup('env', 'ADGUARD_USERNAME') }}"
    password: "{{ lookup('env', 'ADGUARD_PASSWORD') }}"
    url: "{{ lookup('env', 'ADGUARD_URL') }}"
    name: "Kids iPad"
    ids:
      - "192.168.1.100"
    filtering_enabled: true
    parental_enabled: true
    safesearch_enabled: true
    state: present
```

## Available Modules

### Management Modules

| Module | Description |
|--------|-------------|
| **adguard_home_client** | Manage clients with custom filtering and protection settings |
| **adguard_home_filtering** | Manage filtering rules and enable/disable filtering |
| **adguard_home_protection** | Configure parental controls, safe browsing, and safe search |
| **adguard_home_rewrite** | Manage DNS rewrite rules for local hostnames |

### Information Modules

| Module | Description |
|--------|-------------|
| **adguard_home_info** | Retrieve status, statistics, and configuration information |

## Authentication

All modules require admin credentials for your AdGuard Home instance.

### 1. Environment Variables (Recommended)

```bash
export ADGUARD_USERNAME="admin"
export ADGUARD_PASSWORD="your-password"
export ADGUARD_URL="http://192.168.1.1:3000"
```

Then in your playbook:
```yaml
- name: Example task
  pumphouse_p.adguard.adguard_home_client:
    username: "{{ lookup('env', 'ADGUARD_USERNAME') }}"
    password: "{{ lookup('env', 'ADGUARD_PASSWORD') }}"
    url: "{{ lookup('env', 'ADGUARD_URL') }}"
    # ... other parameters
```

### 2. Direct Parameters

```yaml
- name: Example task
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: your-password
    url: http://192.168.1.1:3000
    # ... other parameters
```

### 3. Ansible Vault (Most Secure)

```bash
# Create encrypted variable
ansible-vault encrypt_string 'your-password' --name 'adguard_password'
```

Then in your playbook:
```yaml
- name: Example task
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
    # ... other parameters
```

## Usage Examples

### Enable Protection Features

```yaml
- name: Enable all protection features
  pumphouse_p.adguard.adguard_home_protection:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
    parental_enabled: true
    safebrowsing_enabled: true
    safesearch_enabled: true
```

### Manage Filtering Rules

```yaml
- name: Set custom filtering rules
  pumphouse_p.adguard.adguard_home_filtering:
    username: admin
    password: "{{ adguard_password }}"
    enabled: true
    rules:
      - "# Block ads"
      - "||ads.example.com^"
      - "||tracking.example.net^"
      - "# Allow specific domain"
      - "@@||allowed.example.com^"
```

### Create Clients with Different Settings

```yaml
- name: Create kids device with strict filtering
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    name: "Kids iPad"
    ids:
      - "192.168.1.100"
      - "AA:BB:CC:DD:EE:FF"
    filtering_enabled: true
    parental_enabled: true
    safesearch_enabled: true
    blocked_services:
      - "tiktok"
      - "snapchat"
      - "instagram"
    state: present

- name: Create work device with custom DNS
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    name: "Work Laptop"
    ids:
      - "192.168.1.101"
    filtering_enabled: true
    upstreams:
      - "1.1.1.1"
      - "8.8.8.8"
    tags:
      - "work"
    state: present
```

### Configure DNS Rewrites

```yaml
- name: Add DNS rewrites for local services
  pumphouse_p.adguard.adguard_home_rewrite:
    username: admin
    password: "{{ adguard_password }}"
    domain: "{{ item.domain }}"
    answer: "{{ item.answer }}"
    state: present
  loop:
    - { domain: "server.local", answer: "192.168.1.10" }
    - { domain: "nas.local", answer: "192.168.1.20" }
    - { domain: "homeassistant.local", answer: "192.168.1.30" }
```

### Get Status and Statistics

```yaml
- name: Get AdGuard Home info
  pumphouse_p.adguard.adguard_home_info:
    username: admin
    password: "{{ adguard_password }}"
  register: adguard_info

- name: Display statistics
  ansible.builtin.debug:
    msg: |
      Version: {{ adguard_info.status.version }}
      Total Queries: {{ adguard_info.statistics.num_dns_queries }}
      Blocked: {{ adguard_info.statistics.num_blocked_filtering }}
```

## Documentation

### Module Documentation

View detailed documentation for each module:

```bash
# Client management
ansible-doc pumphouse_p.adguard.adguard_home_client

# Filtering
ansible-doc pumphouse_p.adguard.adguard_home_filtering

# Protection features
ansible-doc pumphouse_p.adguard.adguard_home_protection

# DNS rewrites
ansible-doc pumphouse_p.adguard.adguard_home_rewrite

# Information
ansible-doc pumphouse_p.adguard.adguard_home_info
```

### Example Playbooks

See the `docs/examples/` directory for complete example playbooks:

- **[adguard_home_test.yml](docs/examples/adguard_home_test.yml)** - Test API connectivity and credentials
- **[adguard_home_complete_setup.yml](docs/examples/adguard_home_complete_setup.yml)** - Comprehensive end-to-end setup

### Running Examples

```bash
# Test connection
ansible-playbook docs/examples/adguard_home_test.yml

# Preview changes with check mode
ansible-playbook docs/examples/adguard_home_complete_setup.yml --check

# Run with verbosity
ansible-playbook docs/examples/adguard_home_complete_setup.yml -v
```

## Features

- ✅ **Complete API Coverage** - All major AdGuard Home API endpoints
- ✅ **Idempotent Operations** - Safe to run multiple times
- ✅ **Check Mode Support** - Preview changes before applying
- ✅ **Comprehensive Documentation** - Inline docs and examples
- ✅ **Error Handling** - Clear error messages and validation
- ✅ **Flexible Authentication** - Multiple ways to provide credentials
- ✅ **Client Management** - Per-device filtering and protection settings
- ✅ **Advanced Filtering** - Custom rules with AdGuard syntax
- ✅ **Protection Features** - Parental controls, safe browsing, safe search
- ✅ **DNS Rewrites** - Local hostname resolution
- ✅ **Statistics** - Query logs and blocking statistics
- ✅ **Automated CI/CD** - GitHub Actions for testing and publishing

## CI/CD and Publishing

This collection uses GitHub Actions for automated testing and publishing:

### Automated Workflows

- **🚀 Publish Workflow**: Automatically builds and publishes to Ansible Galaxy on push to `main`
- **🧪 Test Workflow**: Runs sanity tests, linting, and builds on PRs and pushes
- **📦 Multi-version Testing**: Tests against Ansible 2.15, 2.16, 2.17, and devel

### Publishing to Galaxy

The collection is automatically published to Ansible Galaxy when code is pushed to the `main` branch. To enable publishing:

1. Get your [Ansible Galaxy API key](https://galaxy.ansible.com)
2. Add it as a repository secret named `GALAXY_API_KEY`
3. See [.github/PUBLISHING.md](.github/PUBLISHING.md) for detailed instructions

### Local Testing

Before pushing, test locally:

```bash
# Build collection
ansible-galaxy collection build --force

# Run sanity tests
ansible-test sanity --docker -v

# Run linters
yamllint .
ansible-lint
```

See [.github/workflows/README.md](.github/workflows/README.md) for more information about the CI/CD pipeline.

## Common Use Cases

### Home Network Management
- Create different filtering profiles for family members
- Block inappropriate content with parental controls
- Enable safe search for kids' devices
- Block specific services (social media, gaming) on children's devices
- Set up local DNS names for your network devices

### Small Business/Office
- Block malicious domains with safe browsing
- Enforce safe search across all employee devices
- Custom filtering rules for company policies
- Monitor DNS usage with statistics
- Different DNS upstream servers per department

### Privacy-Focused Setup
- Block ads and trackers at the DNS level
- Custom filtering rules for enhanced privacy
- Control which services can be accessed
- Local DNS resolution to reduce external queries

### Homelab/Self-Hosting
- DNS rewrites for local services (NAS, Home Assistant, servers)
- Different filtering levels for different network segments
- Custom upstream DNS servers
- Advanced filtering for IoT devices

## Supported Client Identifiers

Clients can be identified by:
- **IP Address** - Single IP (e.g., `192.168.1.100`)
- **IP Range/CIDR** - Network range (e.g., `192.168.1.0/24`)
- **MAC Address** - Hardware address (e.g., `AA:BB:CC:DD:EE:FF`)
- **ClientID** - AdGuard Home client identifier

## AdGuard Filtering Syntax

The filtering module supports AdGuard's powerful filtering syntax:

```
# Block domain and all subdomains
||example.com^

# Block specific subdomain
||ads.example.com^

# Allow exception (whitelist)
@@||allowed.example.com^

# Block by IP address
127.0.0.1 badsite.com

# Block third-party requests only
||facebook.com^$third-party

# Comments
# This is a comment
```

See [AdGuard Filters Syntax](https://kb.adguard.com/en/general/how-to-create-your-own-ad-filters) for full syntax documentation.

## Tips and Best Practices

1. **Use Check Mode** - Always test with `--check` before applying changes
2. **Secure Credentials** - Use Ansible Vault or environment variables
3. **Test First** - Run `adguard_home_test.yml` before making changes
4. **Register Results** - Capture module output for conditional tasks
5. **Use Tags** - Tag your playbook tasks for selective execution
6. **Version Control** - Store playbooks in git, exclude vault files
7. **Backup Config** - Backup AdGuard Home config before automation
8. **Document Clients** - Use meaningful names and tags for organization

## Troubleshooting

### Connection Issues

```bash
# Test connection
ansible-playbook docs/examples/adguard_home_test.yml

# Check with verbose output
ansible-playbook your-playbook.yml -vvv
```

### Common Errors

- **"Connection failed"** - Check `ADGUARD_URL` and ensure AdGuard Home is running
- **"401 Unauthorized"** - Verify username and password are correct
- **"Connection refused"** - Ensure AdGuard Home is accessible at the specified URL
- **"SSL Error"** - Set `validate_certs: false` if using self-signed certificates

### Getting Help

- Check module documentation: `ansible-doc pumphouse_p.adguard.<module_name>`
- Review examples in `docs/examples/`
- Open an issue: [GitHub Issues](https://github.com/pumphouse-p/pumphouse_p.adguard/issues)
- AdGuard Home docs: [github.com/AdguardTeam/AdGuardHome/wiki](https://github.com/AdguardTeam/AdGuardHome/wiki)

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
- **AdGuard Home**: [adguard.com/adguard-home](https://adguard.com/en/adguard-home/overview.html)
- **AdGuard Home GitHub**: [github.com/AdguardTeam/AdGuardHome](https://github.com/AdguardTeam/AdGuardHome)
- **Ansible Galaxy**: [galaxy.ansible.com/pumphouse_p/adguard](https://galaxy.ansible.com/pumphouse_p/adguard)

## Changelog

### Version 1.0.0 (2026-03-25)

- Initial release for AdGuard Home
- Client management module
- Filtering rules module
- Protection features module (parental, safebrowsing, safesearch)
- DNS rewrite module
- Information/statistics module
- Comprehensive documentation and examples
- Check mode and idempotent operations support

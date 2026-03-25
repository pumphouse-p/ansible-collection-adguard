# Getting Started with AdGuard Home Ansible Collection

This guide will help you set up and use the AdGuard Home Ansible collection.

## Step 1: Install AdGuard Home

### Option A: Linux/macOS Installation Script

```bash
curl -s -S -L https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/scripts/install.sh | sh -s -- -v
```

The installer will:
- Download and install AdGuard Home
- Start the service
- Open the web interface at `http://localhost:3000`

### Option B: Docker

```bash
docker run --name adguardhome \
  -v /path/to/workdir:/opt/adguardhome/work \
  -v /path/to/confdir:/opt/adguardhome/conf \
  -p 53:53/tcp -p 53:53/udp \
  -p 3000:3000/tcp \
  --restart unless-stopped \
  adguard/adguardhome
```

### Option C: Manual Installation

1. Download from [GitHub Releases](https://github.com/AdguardTeam/AdGuardHome/releases)
2. Extract the archive
3. Run `./AdGuardHome` (Linux/macOS) or `AdGuardHome.exe` (Windows)

## Step 2: Initial Setup

1. **Open the web interface:**
   - Navigate to `http://localhost:3000` (or your server's IP)

2. **Complete the setup wizard:**
   - Choose admin username and password
   - Configure DNS port (default: 53)
   - Configure HTTP port (default: 3000)
   - Click "Next" and complete setup

3. **Save your credentials:**
   ```bash
   Username: admin (or your chosen username)
   Password: your-password
   URL: http://192.168.1.1:3000 (use your server's IP)
   ```

## Step 3: Get Your Credentials

AdGuard Home uses **basic authentication** (username and password), not API keys.

### Your credentials are:

- **Username**: The username you created during setup (typically `admin`)
- **Password**: The password you created during setup
- **URL**: `http://<your-server-ip>:3000` (default port is 3000)

### Finding Your Credentials:

If you forgot your credentials, you can reset them:

```bash
# Stop AdGuard Home
sudo systemctl stop AdGuardHome

# Edit the config file
sudo nano /opt/AdGuardHome/AdGuardHome.yaml

# Find the 'users' section and note the username
# To reset password, generate a new bcrypt hash or delete the user entry

# Restart AdGuard Home
sudo systemctl start AdGuardHome
```

## Step 4: Set Up Ansible Authentication

### Method 1: Environment Variables (Recommended)

```bash
export ADGUARD_USERNAME="admin"
export ADGUARD_PASSWORD="your-password"
export ADGUARD_URL="http://192.168.1.1:3000"
```

Add to your `~/.bashrc` or `~/.zshrc` to make permanent:

```bash
echo 'export ADGUARD_USERNAME="admin"' >> ~/.bashrc
echo 'export ADGUARD_PASSWORD="your-password"' >> ~/.bashrc
echo 'export ADGUARD_URL="http://192.168.1.1:3000"' >> ~/.bashrc
source ~/.bashrc
```

### Method 2: Ansible Vault (Most Secure)

```bash
# Create a vault file
ansible-vault create group_vars/all/vault.yml

# Add your credentials:
vault_adguard_username: admin
vault_adguard_password: your-password
vault_adguard_url: http://192.168.1.1:3000
```

In your playbook:

```yaml
vars:
  adguard_username: "{{ vault_adguard_username }}"
  adguard_password: "{{ vault_adguard_password }}"
  adguard_url: "{{ vault_adguard_url }}"
```

### Method 3: Inventory Variables

Add to your inventory file:

```ini
[adguard]
localhost ansible_connection=local

[adguard:vars]
adguard_username=admin
adguard_password=your-password
adguard_url=http://192.168.1.1:3000
```

## Step 5: Test the Connection

```bash
# Install the collection if you haven't already
ansible-galaxy collection install pumphouse_p.adguard

# Test the connection
ansible-playbook docs/examples/adguard_home_test.yml
```

You should see output like:

```
========================================
AdGuard Home Information
========================================

Version:            v0.107.43
DNS Port:           53
HTTP Port:          3000
Protection Enabled: true

Statistics:
- Total DNS Queries:    12345
- Blocked Queries:      5432
...
```

## Step 6: Run Your First Playbook

Create a simple playbook:

```yaml
---
- name: Configure AdGuard Home
  hosts: localhost
  gather_facts: false
  vars:
    adguard_username: "{{ lookup('env', 'ADGUARD_USERNAME') }}"
    adguard_password: "{{ lookup('env', 'ADGUARD_PASSWORD') }}"
    adguard_url: "{{ lookup('env', 'ADGUARD_URL') }}"

  tasks:
    - name: Enable protection features
      pumphouse_p.adguard.adguard_home_protection:
        username: "{{ adguard_username }}"
        password: "{{ adguard_password }}"
        url: "{{ adguard_url }}"
        parental_enabled: true
        safebrowsing_enabled: true
        safesearch_enabled: true

    - name: Create a client
      pumphouse_p.adguard.adguard_home_client:
        username: "{{ adguard_username }}"
        password: "{{ adguard_password }}"
        url: "{{ adguard_url }}"
        name: "My Device"
        ids:
          - "192.168.1.100"
        filtering_enabled: true
        state: present
```

Run it:

```bash
ansible-playbook my-playbook.yml
```

## Troubleshooting

### "Connection refused" Error

**Problem**: Can't connect to AdGuard Home

**Solutions**:
1. Check if AdGuard Home is running:
   ```bash
   sudo systemctl status AdGuardHome
   ```

2. Verify the port is correct (default: 3000):
   ```bash
   netstat -tuln | grep 3000
   ```

3. Check firewall rules:
   ```bash
   sudo ufw allow 3000/tcp
   ```

### "401 Unauthorized" Error

**Problem**: Invalid credentials

**Solutions**:
1. Verify your username and password in the web interface
2. Try logging in manually at `http://your-ip:3000`
3. Check for typos in environment variables:
   ```bash
   echo $ADGUARD_USERNAME
   echo $ADGUARD_PASSWORD
   ```

### "SSL Certificate Error"

**Problem**: Using HTTPS with self-signed certificate

**Solution**: Disable certificate validation:

```yaml
- name: Example task
  pumphouse_p.adguard.adguard_home_client:
    username: "{{ adguard_username }}"
    password: "{{ adguard_password }}"
    url: "{{ adguard_url }}"
    validate_certs: false  # Add this line
    # ... other parameters
```

### Can't Find Credentials

If you installed AdGuard Home but don't remember setting up credentials:

1. Check if you completed the initial setup wizard
2. Navigate to `http://localhost:3000`
3. If setup wizard appears, you haven't completed setup yet
4. If login page appears, try common defaults (but you should have set these during setup)

To reset:

```bash
# Stop AdGuard Home
sudo systemctl stop AdGuardHome

# Backup config
sudo cp /opt/AdGuardHome/AdGuardHome.yaml /opt/AdGuardHome/AdGuardHome.yaml.backup

# Edit config to remove users section
sudo nano /opt/AdGuardHome/AdGuardHome.yaml

# Restart and go through setup wizard again
sudo systemctl start AdGuardHome
```

## Next Steps

1. **Review Examples**: Check `docs/examples/` for complete playbooks
2. **Read Module Docs**: Use `ansible-doc pumphouse_p.adguard.<module_name>`
3. **Run Complete Setup**: Try `docs/examples/adguard_home_complete_setup.yml`
4. **Customize**: Adapt examples to your network setup

## Quick Reference

### Environment Setup

```bash
export ADGUARD_USERNAME="admin"
export ADGUARD_PASSWORD="your-password"
export ADGUARD_URL="http://192.168.1.1:3000"
```

### Test Connection

```bash
ansible-playbook docs/examples/adguard_home_test.yml
```

### View Module Documentation

```bash
ansible-doc pumphouse_p.adguard.adguard_home_client
ansible-doc pumphouse_p.adguard.adguard_home_filtering
ansible-doc pumphouse_p.adguard.adguard_home_protection
ansible-doc pumphouse_p.adguard.adguard_home_rewrite
ansible-doc pumphouse_p.adguard.adguard_home_info
```

### Common Module Parameters

All modules accept:
- `username`: Admin username
- `password`: Admin password (marked as no_log for security)
- `url`: AdGuard Home URL (default: `http://localhost:3000`)
- `validate_certs`: Validate SSL certificates (default: `true`)

## Need Help?

- **AdGuard Home Documentation**: [github.com/AdguardTeam/AdGuardHome/wiki](https://github.com/AdguardTeam/AdGuardHome/wiki)
- **Collection Issues**: [GitHub Issues](https://github.com/pumphouse-p/pumphouse_p.adguard/issues)
- **AdGuard Home Forum**: [forum.adguard.com](https://forum.adguard.com/)

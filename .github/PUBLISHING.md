# Publishing to Ansible Galaxy

This document explains how to set up automatic publishing to Ansible Galaxy using GitHub Actions.

## Overview

The collection is automatically built and published to Ansible Galaxy when code is pushed to the `main` branch.

## Setup Instructions

### 1. Get Your Ansible Galaxy API Key

1. Go to [https://galaxy.ansible.com](https://galaxy.ansible.com)
2. Log in with your account
3. Click on your username (top right) → **Preferences**
4. Click on **API Key**
5. Click **Show API Key** (or generate a new one)
6. Copy the API key

### 2. Add API Key to GitHub Secrets

1. Go to your GitHub repository
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Name: `GALAXY_API_KEY`
5. Value: Paste your Ansible Galaxy API key
6. Click **Add secret**

### 3. Verify Setup

Push a change to the `main` branch and check the Actions tab:

```bash
git add .
git commit -m "Test Galaxy publishing"
git push origin main
```

Go to **Actions** tab in GitHub to see the workflow run.

## Workflows

### Publish Workflow (`.github/workflows/publish.yml`)

**Triggers:**
- Push to `main` branch
- Changes to plugins, roles, galaxy.yml, README, or docs
- Manual trigger (workflow_dispatch)

**Steps:**
1. Checkout code
2. Set up Python and Ansible
3. Validate `galaxy.yml`
4. Build collection with `ansible-galaxy collection build`
5. Upload build artifact to GitHub
6. Publish to Ansible Galaxy (if API key is configured)

### Test Workflow (`.github/workflows/test.yml`)

**Triggers:**
- Pull requests to `main`
- Push to `main` or `develop` branches
- Manual trigger

**Steps:**
1. Run sanity tests with multiple Ansible versions
2. Run yamllint
3. Run ansible-lint
4. Build collection

## Manual Publishing

If you need to publish manually:

```bash
# Build the collection
ansible-galaxy collection build --force

# Publish to Galaxy
ansible-galaxy collection publish pumphouse_p-adguard-*.tar.gz \
  --api-key=YOUR_API_KEY
```

## Versioning

Update the version in `galaxy.yml` before pushing to main:

```yaml
version: 1.0.1
```

The workflow will automatically use this version when publishing.

## Troubleshooting

### "GALAXY_API_KEY secret not set"

The workflow will still build the collection but skip publishing. Add the API key secret to enable publishing.

### Build fails with validation errors

Check the workflow logs for specific errors. Common issues:
- Invalid `galaxy.yml` format
- Missing required fields in module documentation
- Python syntax errors in modules

### Publishing fails

Common causes:
- Invalid API key
- Version already published to Galaxy (update version in galaxy.yml)
- Network issues

## Best Practices

1. **Always update the version** in `galaxy.yml` before releasing
2. **Test locally** before pushing:
   ```bash
   ansible-galaxy collection build
   ansible-test sanity --docker -v
   ```
3. **Review the workflow logs** after each push to ensure successful publishing
4. **Keep your API key secure** - never commit it to the repository

## Resources

- [Ansible Galaxy Documentation](https://galaxy.ansible.com/docs/)
- [Publishing Collections](https://docs.ansible.com/ansible/latest/dev_guide/developing_collections_distributing.html)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

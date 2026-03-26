# GitHub Actions Workflows

This directory contains automated workflows for the AdGuard Home Ansible Collection.

## Workflows

### 🚀 Publish (`publish.yml`)

Automatically builds and publishes the collection to Ansible Galaxy when code is pushed to the `main` branch.

**Triggers:**
- Push to `main` branch (when plugins, roles, docs, or galaxy.yml change)
- Manual trigger via GitHub Actions UI

**What it does:**
1. ✅ Validates `galaxy.yml` syntax
2. 📦 Builds collection with `ansible-galaxy collection build`
3. 💾 Uploads build artifact to GitHub
4. 🌐 Publishes to Ansible Galaxy (if `GALAXY_API_KEY` is configured)

**Setup required:**
- Add `GALAXY_API_KEY` secret to repository (see [PUBLISHING.md](../PUBLISHING.md))

### 🧪 Test (`test.yml`)

Runs tests and linting on pull requests and pushes.

**Triggers:**
- Pull requests to `main`
- Push to `main` or `develop` branches
- Manual trigger via GitHub Actions UI

**What it does:**
1. 🔍 **Sanity tests**: Tests against multiple Ansible versions (2.15, 2.16, 2.17, devel)
2. 📝 **Linting**: Runs yamllint and ansible-lint
3. 📦 **Build test**: Ensures collection builds successfully

## Status Badges

Add these to your README.md:

```markdown
![Build and Publish](https://github.com/pumphouse-p/pumphouse_p.adguard/workflows/Build%20and%20Publish%20Collection%20to%20Ansible%20Galaxy/badge.svg)
![Test](https://github.com/pumphouse-p/pumphouse_p.adguard/workflows/Test%20Collection/badge.svg)
```

## Manual Workflow Trigger

You can manually trigger workflows from the GitHub Actions tab:

1. Go to **Actions** in your repository
2. Select the workflow you want to run
3. Click **Run workflow**
4. Choose the branch
5. Click **Run workflow**

## Configuration Files

- `.yamllint` - YAML linting configuration
- `.ansible-lint` - Ansible linting configuration
- `ansible.cfg` - Ansible configuration for local testing

## Workflow Artifacts

Build artifacts are available in the workflow run:
- **Publish workflow**: Artifacts kept for 30 days
- **Test workflow**: Artifacts kept for 7 days

Download artifacts from the workflow run page in GitHub Actions.

## Troubleshooting

### Workflow fails with "GALAXY_API_KEY not set"

This is a warning, not an error. The collection builds successfully but doesn't publish.

**Fix:** Add your Galaxy API key as a repository secret (see [PUBLISHING.md](../PUBLISHING.md))

### Sanity tests fail

Check the specific errors in the workflow logs. Common issues:
- Missing or incorrect module documentation
- Invalid Python syntax
- Import errors

**Fix locally:**
```bash
ansible-test sanity --docker -v
```

### Linting failures

yamllint or ansible-lint found issues in your code.

**Fix locally:**
```bash
yamllint .
ansible-lint
```

## Local Testing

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

## More Information

See [PUBLISHING.md](../PUBLISHING.md) for detailed publishing setup instructions.

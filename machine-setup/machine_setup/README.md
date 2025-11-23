# Machine Setup Scripts

Comprehensive, production-ready scripts for setting up and maintaining macOS development environments with best practices built-in.

## Architecture

```
machine-setup/machine_setup/
├── lib/
│   └── common.sh              # Shared utilities and functions
├── setup.sh                   # Main orchestrator script
├── brewfile-maintenance.sh    # Brewfile package management
├── package.sh                 # Analytics environment setup (M1 Pro)
├── startup.sh                 # Complete startup environment
└── README.md                  # This file
```

## Quick Start

### Check System Status
```bash
./setup.sh status
```

### Set Up Analytics Environment
```bash
./setup.sh analytics
```

### Set Up Complete Startup Environment
```bash
./setup.sh startup
```

### Verify Brewfile Packages
```bash
./setup.sh minimal
```

### Run Brewfile Maintenance
```bash
./setup.sh brewfile check      # Check for missing packages
./setup.sh brewfile monthly    # Run monthly maintenance
./setup.sh brewfile status     # Show Brewfile status
```

## Profiles

### 1. Minimal Profile
**Time:** < 1 minute
**Purpose:** Quick verification of Brewfile packages

```bash
./setup.sh minimal
```

**What it does:**
- Verifies all Brewfile packages are installed
- Fast health check
- No installations

### 2. Analytics Profile
**Time:** 15-30 minutes
**Purpose:** Complete analytics and data science environment

```bash
./setup.sh analytics
```

**What it installs:**
- Python 3.13 with analytics packages
- PostgreSQL, Redis, DuckDB databases
- Jupyter Lab environment
- ML tools: pandas, numpy, scikit-learn, tensorflow
- Memory-efficient tools: polars, dask
- Optimized for M1 Pro (16GB RAM)

**Post-setup commands:**
- `check-env` - Verify analytics environment
- `activate-analytics` - Activate Python environment
- `start-jupyter` - Launch Jupyter Lab
- `new-project <name>` - Create analytics project

### 3. Startup Profile
**Time:** 30-60 minutes
**Purpose:** Complete Day 1 startup development stack

```bash
./setup.sh startup
```

**What it installs:**
- **Languages:** Python, Node.js, Go, Rust, Java, PHP, Ruby
- **Databases:** PostgreSQL, MySQL, MongoDB, Redis, DuckDB, Elasticsearch
- **Containers:** Docker, Kubernetes, Helm, K9s
- **Cloud:** AWS CLI, Azure CLI, Google Cloud SDK, Terraform
- **DevOps:** GitHub CLI, GitLab Runner, Ansible, Packer
- **Security:** OWASP tools, Vault, secret management
- **Mobile:** React Native, Flutter tools
- **Modern CLI:** eza, bat, fd, ripgrep, fzf, starship

**Post-setup commands:**
- `startup-check` - Verify startup environment
- `startup-env web` - Switch to web development mode
- `new-fullstack <name>` - Create full-stack project
- `new-saas <name>` - Create SaaS project
- `dev-env start` - Start all development services

## Brewfile Management

The `brewfile-maintenance.sh` script provides comprehensive Brewfile operations:

```bash
# Via orchestrator
./setup.sh brewfile [command]

# Or directly
./brewfile-maintenance.sh [command]
```

### Commands

| Command | Description |
|---------|-------------|
| `check` | Check if all Brewfile packages are installed |
| `install` | Install missing packages from Brewfile |
| `update` | Update Homebrew and upgrade all packages |
| `cleanup` | Remove packages not in Brewfile |
| `snapshot` | Create version snapshot (Brewfile.lock) |
| `regenerate` | Generate new Brewfile from installed packages |
| `audit` | Check for vulnerabilities and outdated packages |
| `validate` | Validate Brewfile syntax and availability |
| `doctor` | Run Homebrew diagnostics |
| `status` | Show Brewfile status and statistics |
| `monthly` | Run monthly maintenance routine |
| `quarterly` | Run quarterly maintenance routine |

### Examples

```bash
# Check for missing packages
./setup.sh brewfile check

# Install all missing packages
./setup.sh brewfile install

# Run monthly maintenance
./setup.sh brewfile monthly

# Validate Brewfile
./setup.sh brewfile validate

# Show status
./setup.sh brewfile status
```

## Safety Features

### 1. Idempotent Operations
All operations are safe to run multiple times:
- Checks if packages already exist before installing
- Skips already configured settings
- No duplicate installations

### 2. Dry-Run Mode
Preview what would be done without making changes:

```bash
./setup.sh --dry-run analytics
./setup.sh --dry-run brewfile update
```

### 3. Automatic Backups
Critical operations create automatic backups:
- Brewfile backed up before regeneration
- Shell config backed up before modification
- Keeps last 10 backups automatically

### 4. Confirmation Prompts
Interactive prompts for destructive operations:
- Package cleanup requires confirmation
- Major installations require confirmation
- Default to safe options (No)

### 5. Comprehensive Logging
All operations logged to files:
- Logs stored in `~/.machine-setup/logs/`
- Timestamped entries
- Automatic log rotation (keeps last 10)

### 6. Error Handling
Robust error handling and recovery:
- Strict mode (`set -euo pipefail`)
- Error traps with stack traces
- Graceful cleanup on failure

## Common Library

The `lib/common.sh` library provides shared functionality:

### Logging Functions
```bash
info "Information message"
success "Success message"
warning "Warning message"
error "Error message"
debug "Debug message"  # Only shown with DEBUG=true
```

### System Detection
```bash
declare -A sys_info
detect_system sys_info
echo "Cores: ${sys_info[cpu_cores]}"
echo "Memory: ${sys_info[memory_gb]}GB"
echo "Tier: ${sys_info[tier]}"
```

### Idempotent Installations
```bash
brew_install_package "postgresql@15"
brew_install_cask "visual-studio-code"
npm_install_global "typescript"
pip_install_package "pandas"
brew_start_service "postgresql@15"
```

### User Interaction
```bash
if confirm "Continue with installation?" "y"; then
    # User confirmed
fi
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DRY_RUN` | Enable dry-run mode | `false` |
| `DEBUG` | Enable debug output | `false` |
| `BREWFILE` | Path to Brewfile | `./Brewfile` |

### Usage

```bash
# Dry-run mode
DRY_RUN=true ./setup.sh analytics

# Debug mode
DEBUG=true ./setup.sh analytics

# Custom Brewfile location
BREWFILE=/path/to/Brewfile ./brewfile-maintenance.sh check
```

## Files & Directories

### Created Directories
```
~/.machine-setup/
├── logs/              # Operation logs
├── backups/           # Backup files
└── config/            # Configuration files

~/.python-envs/        # Python virtual environments
~/.local/bin/          # User scripts and utilities
~/workspace/           # Project workspace
~/data/                # Data files
```

### Log Files
```
~/.machine-setup/logs/
├── setup-orchestrator_20250123_143022.log
├── brewfile-maintenance_20250123_142015.log
└── ...
```

### Backup Files
```
~/.machine-setup/backups/
└── Brewfile.backup.20250123_141530

./machine_setup/.brew-backups/
└── Brewfile.backup.20250123_141530
```

## Troubleshooting

### View Logs
```bash
# Latest log
tail -f ~/.machine-setup/logs/*.log

# Specific script log
tail -f ~/.machine-setup/logs/brewfile-maintenance_*.log
```

### Run in Debug Mode
```bash
DEBUG=true ./setup.sh analytics
```

### Test Without Changes
```bash
./setup.sh --dry-run analytics
```

### Verify Prerequisites
```bash
# Check Xcode Command Line Tools
xcode-select -p

# Check Homebrew
brew --version

# Check system status
./setup.sh status
```

### Common Issues

**Issue:** "Brewfile not found"
**Solution:** Run from the script directory or set `BREWFILE` environment variable

**Issue:** "Permission denied"
**Solution:** Make scripts executable: `chmod +x *.sh`

**Issue:** "Xcode tools missing"
**Solution:** Install with `xcode-select --install`

**Issue:** "Homebrew not found"
**Solution:** Install from https://brew.sh

## Development

### Adding New Profiles

1. Create script in `machine_setup/` directory
2. Add profile function in `setup.sh`
3. Update help text
4. Document in this README

### Extending Common Library

1. Add function to `lib/common.sh`
2. Document function with comments
3. Use in scripts by sourcing common.sh

### Testing

```bash
# Test dry-run mode
./setup.sh --dry-run minimal
./setup.sh --dry-run brewfile check

# Test idempotency
./setup.sh minimal
./setup.sh minimal  # Should succeed again

# Test error handling
# (Intentionally break something and verify cleanup)
```

## Best Practices

### When Using Scripts

1. **Always review logs** after setup
2. **Use dry-run mode** for testing
3. **Keep backups** of customized files
4. **Run status** before major operations
5. **Document customizations** in comments

### When Modifying Scripts

1. **Maintain idempotency** - all operations must be rerunnable
2. **Use common library** - don't duplicate code
3. **Add error handling** - use trap and cleanup functions
4. **Test thoroughly** - test normal and error cases
5. **Update documentation** - keep README in sync

### Recommended Maintenance Schedule

| Frequency | Command | Purpose |
|-----------|---------|---------|
| Weekly | `./setup.sh status` | Quick health check |
| Monthly | `./setup.sh brewfile monthly` | Update packages, audit security |
| Quarterly | `./setup.sh brewfile quarterly` | Major updates, review setup |

## Examples

### Daily Development Workflow
```bash
# Morning routine
./setup.sh status                  # Check system health
./setup.sh brewfile check         # Verify packages

# Start working
activate-analytics                 # Or startup-env web
new-project my-analysis           # Create new project
```

### Setting Up New Machine
```bash
# 1. Clone repository
git clone <repo-url>
cd machine-setup/machine_setup

# 2. Check status
./setup.sh status

# 3. Choose profile
./setup.sh analytics    # For data science
# OR
./setup.sh startup      # For full startup stack

# 4. Verify setup
check-env              # Analytics
startup-check          # Startup
```

### Monthly Maintenance
```bash
# Run monthly maintenance
./setup.sh brewfile monthly

# Check for issues
./setup.sh brewfile doctor

# Review logs
tail -f ~/.machine-setup/logs/*.log
```

## Contributing

When contributing improvements:

1. Follow existing code style
2. Maintain backward compatibility
3. Add tests for new features
4. Update documentation
5. Test on clean system if possible

## License

See repository LICENSE file.

## Support

For issues or questions:
1. Check troubleshooting section
2. Review logs in `~/.machine-setup/logs/`
3. Run with `--debug` flag
4. Open issue with logs attached

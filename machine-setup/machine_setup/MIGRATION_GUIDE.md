# Migration Guide: Old → New Script Usage

## Quick Reference

### Checking Status

```bash
# Old way: No unified status command
ls -la *.sh
brew list | wc -l

# New way: Unified status
./setup.sh status
```

**Output:**
```
System Information:
  Architecture: arm64
  OS: Darwin 15.6
  CPU: Apple M1 Pro
  Cores: 10
  Memory: 16GB
  Tier: mid-range

Available Setup Scripts:
  ✓ brewfile-maintenance.sh
  ✓ package.sh (Analytics)
  ✓ startup.sh (Startup)

Core Tools Status:
  ✓ Homebrew
  ✓ Python
  ...
```

### Brewfile Operations

```bash
# Old way: Direct script invocation
./brewfile-maintenance.sh check
./brewfile-maintenance.sh monthly

# New way: Via orchestrator (recommended)
./setup.sh brewfile check
./setup.sh brewfile monthly

# Both ways still work!
```

### Running Complete Setups

```bash
# Old way: Run scripts directly
./package.sh        # Analytics setup
./startup.sh        # Startup setup

# New way: Via profiles
./setup.sh analytics    # Analytics profile
./setup.sh startup      # Startup profile
./setup.sh minimal      # Just verify Brewfile
```

### Dry-Run Mode

```bash
# Old way: Not available
# Had to risk running commands to see what would happen

# New way: Dry-run for everything
./setup.sh --dry-run analytics
./setup.sh --dry-run brewfile update
./brewfile-maintenance.sh --dry-run cleanup

# Or via environment
DRY_RUN=true ./setup.sh analytics
```

### Debug Mode

```bash
# Old way: Limited debugging
# Had to add echo statements manually

# New way: Built-in debug mode
./setup.sh --debug analytics
./brewfile-maintenance.sh --debug check

# Or via environment
DEBUG=true ./setup.sh brewfile monthly
```

## Command Mapping

| Old Command | New Command | Notes |
|-------------|-------------|-------|
| `./brewfile-maintenance.sh check` | `./setup.sh brewfile check` | Both work |
| `./package.sh` | `./setup.sh analytics` | Orchestrated |
| `./startup.sh` | `./setup.sh startup` | Orchestrated |
| *(none)* | `./setup.sh status` | New feature |
| *(none)* | `./setup.sh --dry-run <profile>` | New feature |
| *(none)* | `./setup.sh --debug <profile>` | New feature |

## Environment Variables

### New Variables

```bash
# Dry-run mode (preview without changes)
DRY_RUN=true ./setup.sh analytics

# Debug mode (verbose output)
DEBUG=true ./setup.sh brewfile check

# Custom Brewfile location
BREWFILE=/path/to/Brewfile ./setup.sh brewfile check
```

## Common Workflows

### Daily Development

**Old Way:**
```bash
# Check if tools are installed
brew list | grep postgres
which python3
which docker

# Update packages
brew update && brew upgrade

# Check analytics environment
source ~/.python-envs/analytics/bin/activate
python --version
deactivate
```

**New Way:**
```bash
# Single status check
./setup.sh status

# Monthly maintenance
./setup.sh brewfile monthly

# Verify analytics environment
check-env  # Utility created by analytics profile
```

### Setting Up New Machine

**Old Way:**
```bash
# Had to remember multiple commands
./brewfile-maintenance.sh install
./package.sh
# Wait... or was it ./startup.sh?
# Check logs to see what happened
```

**New Way:**
```bash
# Preview what will be installed
./setup.sh --dry-run analytics

# Run setup
./setup.sh analytics

# Verify everything
./setup.sh status
```

### Troubleshooting

**Old Way:**
```bash
# Hard to find logs
cat package_setup_20231123.log
# Where are the other logs?

# Unclear what went wrong
./package.sh  # Fails with unclear error
```

**New Way:**
```bash
# All logs in one place
ls ~/.machine-setup/logs/

# View latest log
tail -f ~/.machine-setup/logs/*.log

# Debug mode for more details
./setup.sh --debug analytics

# Check specific component
./setup.sh brewfile validate
```

## Safety Features Comparison

### Idempotency

**Old Way:**
```bash
./package.sh
# Run twice = errors and duplicate installations

brew install postgresql@15
# Error: postgresql@15 already installed
```

**New Way:**
```bash
./setup.sh analytics
# Run twice = safely skips installed items

brew_install_package "postgresql@15"
# ✓ Already installed: postgresql@15 (no error)
```

### Backups

**Old Way:**
```bash
# Manual backup required
cp Brewfile Brewfile.backup
./brewfile-maintenance.sh regenerate
```

**New Way:**
```bash
# Automatic backup before changes
./setup.sh brewfile regenerate
# Creates: ~/.machine-setup/backups/Brewfile.backup.20231123_142015

# Keeps last 10 backups automatically
```

### Confirmations

**Old Way:**
```bash
# No confirmation, just runs
./brewfile-maintenance.sh cleanup
# Oops! Deleted packages I wanted
```

**New Way:**
```bash
# Confirmation for destructive operations
./setup.sh brewfile cleanup
# Shows what will be removed
# Asks: "Proceed with cleanup? [y/N]"
# Default is safe (N)
```

## Performance Comparison

### Checking Package Status

**Old Way:**
```bash
time (
  brew list postgresql@15 >/dev/null 2>&1
  echo $?
)
# Error if not installed
```

**New Way:**
```bash
time brew_install_package "postgresql@15"
# ✓ Already installed: postgresql@15
# Silently succeeds, ~10ms check
```

### Re-running Setup

**Old Way:**
```bash
./package.sh
# 15-30 minutes (reinstalls everything)
# Many errors from duplicate installations
```

**New Way:**
```bash
./setup.sh analytics
# < 1 minute (skips installed items)
# No errors, just verification
```

## Debugging Comparison

### Error Investigation

**Old Way:**
```bash
./package.sh
# Error at line 523
# No context, no stack trace
# Manual investigation required
```

**New Way:**
```bash
./setup.sh analytics
# ✗ Script failed at line 523 with exit code 1
# Stack trace:
#   523 setup.sh main
#   104 analytics_profile install_databases
#   56 common.sh brew_install_package
# Automatic error context
```

### Logging

**Old Way:**
```bash
# Logs in script directory
ls -la package_*.log startup_*.log
# Mixed with other files
# No automatic cleanup
```

**New Way:**
```bash
# Centralized logs
ls ~/.machine-setup/logs/
# setup-orchestrator_20231123_142015.log
# brewfile-maintenance_20231123_143022.log

# Automatic rotation (keeps last 10)
# Easy to find and grep
```

## Breaking Changes

**None!** All old commands still work:

```bash
# These all still work exactly as before
./brewfile-maintenance.sh check
./brewfile-maintenance.sh monthly
./package.sh
./startup.sh

# But we recommend using the orchestrator
./setup.sh brewfile check
./setup.sh analytics
./setup.sh startup
```

## Recommended Migration Path

### Phase 1: Learn New Commands (Week 1)
- Run `./setup.sh status` to see current state
- Try `./setup.sh --dry-run brewfile check`
- Read the README.md

### Phase 2: Use Orchestrator (Week 2)
- Start using `./setup.sh brewfile <cmd>` instead of direct calls
- Use `./setup.sh status` for health checks
- Explore dry-run mode

### Phase 3: Full Adoption (Week 3+)
- Use orchestrator for all operations
- Leverage new features (dry-run, debug, status)
- Report any issues or improvements

## Benefits You'll Get

### Immediate
- ✅ Safer operations (dry-run, confirmations, backups)
- ✅ Better error messages with context
- ✅ Unified status command
- ✅ Centralized logs

### Within First Week
- ✅ Faster re-runs (idempotent operations)
- ✅ Easier troubleshooting (debug mode)
- ✅ More confidence (can preview with dry-run)

### Long Term
- ✅ Consistent experience across all scripts
- ✅ Less maintenance (shared common library)
- ✅ Better documentation
- ✅ Easier to extend

## Getting Help

### View Help
```bash
./setup.sh help                    # Orchestrator help
./brewfile-maintenance.sh help     # Brewfile help
```

### Check Status
```bash
./setup.sh status                  # System status
```

### Debug Issues
```bash
./setup.sh --debug <profile>       # Debug mode
tail -f ~/.machine-setup/logs/*.log # View logs
```

### Common Issues

**Issue:** "Script not executable"
```bash
# Solution
chmod +x setup.sh brewfile-maintenance.sh
```

**Issue:** "Common library not found"
```bash
# Solution: Run from correct directory
cd /path/to/machine-setup/machine_setup
./setup.sh status
```

**Issue:** "Want to see what would happen"
```bash
# Solution: Use dry-run mode
./setup.sh --dry-run analytics
```

## Questions?

Read the documentation:
- `README.md` - Complete usage guide
- `REFACTORING.md` - Technical details on changes
- `MIGRATION_GUIDE.md` - This file

Check logs:
- `~/.machine-setup/logs/` - All operation logs

Run help:
- `./setup.sh help`
- `./brewfile-maintenance.sh help`

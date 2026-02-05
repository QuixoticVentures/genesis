# One-Command Setup Guide

**TRUE one-command setup is now available!** 🎉

This guide shows you how to use the new bootstrap wrapper and Makefile for instant machine setup from the root directory.

---

## 🚀 Quick Start (One Command)

### Option 1: Bootstrap Wrapper (Recommended for First-Time Users)

```bash
# From the root directory: genesis/machine-setup/
./setup                    # Default: Genesis Startup environment
```

That's it! The script will:
1. ✅ Validate your Python environment
2. ✅ Install the machine-setup package automatically
3. ✅ Run the complete setup
4. ✅ Configure your development environment

### Option 2: Make Commands (Recommended for Power Users)

```bash
# From the root directory: genesis/machine-setup/
make setup-genesis         # Genesis Startup environment
make setup-analytics       # M1 Analytics environment
make doctor               # System health check
```

---

## 📋 Complete Command Reference

### Bootstrap Wrapper (`./setup`)

#### Basic Usage

```bash
# Default profile (genesis-startup)
./setup

# Specific profiles
./setup genesis-startup    # Complete Day 1 startup stack (200+ tools)
./setup m1-analytics       # M1 Pro optimized analytics environment
./setup minimal           # Quick Brewfile verification

# Show available profiles
./setup --list

# Get profile details
./setup --info genesis-startup
./setup --info m1-analytics

# Help
./setup --help
```

#### Advanced Options

```bash
# Dry-run (see what would be installed)
./setup genesis-startup --dry-run

# Verbose output
./setup genesis-startup --verbose

# Skip validation checks
./setup genesis-startup --skip-validation

# Continue on non-critical errors
./setup genesis-startup --continue-on-error

# Custom configuration overrides
./setup genesis-startup --override "optimizations.threads.numpy_threads=12"
./setup genesis-startup --override "modules.development.python.version=3.12"
```

---

### Makefile Commands

#### Installation

```bash
make install              # Install machine-setup package
make uninstall           # Uninstall package
make reinstall           # Reinstall package
```

#### Setup Profiles

```bash
make setup-genesis       # Complete Day 1 startup (200+ tools, 8 disciplines)
make setup-analytics     # M1 Pro analytics environment
make setup-minimal       # Minimal setup (Brewfile verification)
make setup-default       # Default essential tools

# Dry-run modes
make dry-run-genesis     # Show what would be installed
make dry-run-analytics   # Show analytics installation plan
```

#### Information & Diagnostics

```bash
make list-profiles       # List all available profiles
make info-genesis        # Show Genesis Startup profile details
make info-analytics      # Show M1 Analytics profile details
make system-info         # Display comprehensive system information

make doctor             # Run system health check
make doctor-genesis     # Health check for Genesis profile
make doctor-analytics   # Health check for M1 Analytics profile

make validate-genesis    # Validate Genesis profile configuration
make validate-analytics  # Validate M1 Analytics profile configuration

make status             # Show current installation status
make version            # Show package version
```

#### Migration from Legacy Scripts

```bash
make migrate-startup     # Migrate from legacy startup.sh
make migrate-package     # Migrate from legacy package.sh
make analyze-startup     # Analyze startup.sh (no migration)
make analyze-package     # Analyze package.sh (no migration)
```

#### Development

```bash
make dev-install        # Install with development dependencies
make test              # Run test suite
make test-unit         # Run unit tests only
make test-integration  # Run integration tests
make test-coverage     # Run tests with coverage report

make lint              # Run linting checks
make format            # Format code with black
make type-check        # Run type checking with mypy
make check-all         # Run all checks (lint, type-check, test)
```

#### Maintenance

```bash
make clean             # Clean build artifacts and cache files
make clean-all         # Complete cleanup (artifacts + uninstall)
make update            # Update package and dependencies
```

#### Quick Aliases

```bash
make s                 # Alias for setup-genesis
make a                 # Alias for setup-analytics
make d                 # Alias for doctor
make i                 # Alias for info-genesis
make l                 # Alias for list-profiles
make t                 # Alias for test
```

#### Special Commands

```bash
make bootstrap         # Interactive bootstrap (install + genesis with confirmation)
make help             # Show all available commands with descriptions
make shell-setup      # Show shell integration commands
```

---

## 🎯 Common Workflows

### First-Time Setup

```bash
# Method 1: Using bootstrap wrapper
./setup genesis-startup

# Method 2: Using Make
make setup-genesis

# Or start with analytics
./setup m1-analytics
# OR
make setup-analytics
```

### Check Before Installing

```bash
# See what would be installed
./setup genesis-startup --dry-run
# OR
make dry-run-genesis

# Check system compatibility
make doctor
```

### Get Profile Information

```bash
# List all profiles
./setup --list
# OR
make list-profiles

# Get details about a specific profile
./setup --info genesis-startup
# OR
make info-genesis
```

### Verify Installation

```bash
# Run health check
make doctor

# Check specific profile
make doctor-genesis

# Validate configuration
make validate-genesis

# Show installation status
make status
```

### Development Workflow

```bash
# Install for development
make dev-install

# Make changes to code
# ...

# Run checks
make lint
make format
make type-check
make test

# Or run all checks at once
make check-all
```

---

## 📊 Comparison: Before vs After

### Before (Multi-Step)

```bash
# Required 2+ steps
cd genesis/machine-setup
pip install -e .                                  # Step 1
machine-setup setup --profile genesis-startup     # Step 2

# OR navigate into subdirectory
cd genesis/machine-setup/machine_setup
./setup.sh startup
```

**Issues:**
- ❌ Multiple commands required
- ❌ Must understand pip installation
- ❌ Not intuitive for first-time users
- ❌ Hidden in subdirectories

### After (One Command)

```bash
# From root directory: genesis/machine-setup/
./setup                    # ONE command - uses default profile
./setup genesis-startup    # ONE command - specific profile
make setup-genesis        # ONE command - via Make

# Everything else is automatic!
```

**Benefits:**
- ✅ Single command from root directory
- ✅ Automatic package installation
- ✅ Intuitive and user-friendly
- ✅ Handles all complexity internally
- ✅ Proper error messages and guidance

---

## 🔧 Profile Comparison

| Profile | Setup Time | Tools | Use Case | Command |
|---------|-----------|-------|----------|---------|
| **genesis-startup** | 18-25 min | 200+ tools | Complete Day 1 startup stack | `./setup genesis-startup` |
| **m1-analytics** | 22-30 min | 50+ tools | M1 Pro analytics environment | `./setup m1-analytics` |
| **minimal** | < 1 min | Verification | Quick health check | `./setup minimal` |
| **default** | ~10 min | Essential | Basic development setup | `./setup default` |

### Genesis Startup Profile

**Coverage:**
- 🔧 All programming languages (Python, Node, Go, Rust, Java, PHP)
- 🗄️ All databases (PostgreSQL, MySQL, MongoDB, Redis, DuckDB, ClickHouse)
- 🐳 Container & orchestration (Docker, Kubernetes, Helm)
- ☁️ Cloud tools (AWS, GCP, Azure CLIs)
- 🔒 Security tools (nmap, burp-suite, vault, OWASP tools)
- 🎨 Product engineering (Figma, design tools, mobile dev)
- 📊 Data & analytics (Python ML stack, Jupyter, big data)
- 🚀 Growth & marketing tools
- 💼 Sales & customer tools

**Target:** 99.999th percentile development environment

### M1 Analytics Profile

**Optimizations:**
- 🍎 Apple Silicon native ARM64 tuning
- 🧠 Memory management for 16GB RAM
- ⚡ Hardware-specific threading (BLAS, NumPy, etc.)
- 📈 Performance monitoring built-in

**Tools:**
- Python 3.13 with full analytics stack
- Jupyter Lab environment
- ML libraries (TensorFlow, PyTorch, scikit-learn)
- Data tools (pandas, polars, dask)
- Databases optimized for analytics

**Target:** 99th percentile analytics environment

---

## 🎓 Examples

### Example 1: Complete First-Time Setup

```bash
# Navigate to machine-setup directory
cd ~/git/genesis/machine-setup

# Run one-command setup
./setup genesis-startup

# Wait 18-25 minutes...
# ✅ Done! 200+ tools installed
```

### Example 2: Quick Health Check

```bash
# Check if everything is working
make doctor

# Or check a specific profile
make doctor-genesis
```

### Example 3: See What Would Be Installed

```bash
# Dry-run before actual installation
./setup genesis-startup --dry-run

# Review the list, then install for real
./setup genesis-startup
```

### Example 4: Custom Configuration

```bash
# Override specific settings
./setup genesis-startup \
  --override "optimizations.threads.numpy_threads=16" \
  --override "modules.development.python.version=3.12" \
  --override "optimizations.memory.container_memory=8GB"
```

### Example 5: Analytics Environment

```bash
# M1 Pro optimized setup
./setup m1-analytics

# Or via Make
make setup-analytics
```

### Example 6: Development Workflow

```bash
# Install for development
make dev-install

# Run tests
make test

# Format code
make format

# Run all checks
make check-all
```

---

## ⚡ Shell Integration (Optional)

Add these aliases to your `~/.zshrc` or `~/.bashrc` for even faster access:

```bash
# Machine Setup aliases
alias ms='make -C ~/git/genesis/machine-setup'
alias ms-genesis='make -C ~/git/genesis/machine-setup setup-genesis'
alias ms-analytics='make -C ~/git/genesis/machine-setup setup-analytics'
alias ms-doctor='make -C ~/git/genesis/machine-setup doctor'
alias ms-status='make -C ~/git/genesis/machine-setup status'

# Then run from anywhere:
ms-genesis      # Setup Genesis from any directory
ms-doctor       # Run health check from anywhere
ms-status       # Check status from anywhere
```

To generate these aliases automatically:

```bash
make shell-setup
```

---

## 🆘 Troubleshooting

### Issue: `./setup: command not found`

**Solution:**
```bash
# Make sure you're in the right directory
cd /path/to/genesis/machine-setup

# Verify file exists and is executable
ls -la ./setup
chmod +x ./setup

# Run again
./setup
```

### Issue: `Python 3 is required but not found`

**Solution:**
```bash
# Install Python 3.9+
# macOS:
brew install python@3.13

# Linux:
sudo apt install python3 python3-pip

# Verify installation
python3 --version
```

### Issue: `pip: command not found`

**Solution:**
```bash
# Install pip
python3 -m ensurepip --upgrade

# Or on some systems
sudo apt install python3-pip
```

### Issue: Permission denied

**Solution:**
```bash
# Fix ownership
sudo chown -R $(whoami) ~/git/genesis/machine-setup

# Try again
./setup genesis-startup
```

### Issue: Installation failed

**Solution:**
```bash
# Check logs
cat /tmp/machine-setup-install.log

# Try with verbose mode
./setup genesis-startup --verbose

# Or check system health
make doctor
```

---

## 📈 Success Metrics

After running the one-command setup, you should have:

- ✅ **Package installed**: `machine-setup --version` works
- ✅ **Profile setup complete**: All tools installed and verified
- ✅ **Health check passes**: `make doctor` shows green status
- ✅ **Commands work**: Core development tools accessible
- ✅ **Environment configured**: Shell, paths, and configurations set

### Verify Your Installation

```bash
# Check installation
make status

# Run comprehensive health check
make doctor

# Verify specific profile
make validate-genesis

# Test system information
make system-info
```

---

## 🎯 Next Steps

After successful one-command setup:

1. **Verify Installation**
   ```bash
   make doctor
   make status
   ```

2. **Restart Shell**
   ```bash
   # Apply new environment variables
   exec $SHELL
   ```

3. **Test Core Tools**
   ```bash
   python3 --version
   node --version
   docker --version
   kubectl version --client
   ```

4. **Create First Project**
   ```bash
   # If you installed Genesis Startup
   new-saas my-startup
   new-fullstack my-app
   ```

5. **Read Documentation**
   - `README.md` - Main documentation
   - `docs/` - Detailed guides
   - `./setup --help` - All available options
   - `make help` - All make targets

---

## 📚 Additional Resources

- **Main README**: [README.md](./README.md)
- **Migration Guide**: [docs/setup-migration-guide.md](./docs/setup-migration-guide.md)
- **Profile Documentation**: Run `./setup --info <profile-name>`
- **System Requirements**: Run `make system-info`
- **Troubleshooting**: Run `make doctor`

---

## 🎉 Summary

**You now have TRUE one-command setup!**

```bash
# Just run this from the root directory:
./setup genesis-startup

# Or use Make:
make setup-genesis

# That's it! Everything else is automatic.
```

**Benefits:**
- ✅ Single command from root directory
- ✅ Automatic package installation
- ✅ Intelligent error handling
- ✅ Progress tracking and feedback
- ✅ Comprehensive validation
- ✅ User-friendly experience

**Time savings:**
- Before: ~2 minutes of setup steps + 20 minutes installation
- After: 10 seconds + 20 minutes installation
- **Net savings**: ~2 minutes per setup, 100% reduction in friction

Enjoy your streamlined machine setup experience! 🚀

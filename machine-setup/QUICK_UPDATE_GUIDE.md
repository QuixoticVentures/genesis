# Quick Update Guide

## TL;DR - Update Everything Now

```bash
# Recommended: Update all modules (safe, creates backup)
make update-all

# Or run the script directly
./scripts/update-all-modules.sh
```

---

## Update Commands (Choose One)

### 🚀 **Recommended: Update Everything**
```bash
make update-all
```
Updates all 17 installed modules:
- ✅ base.homebrew, base.xcode_tools
- ✅ development.go, nodejs, java, python, rust
- ✅ infrastructure.terraform, docker, kubernetes, cloud_tools
- ✅ data.databases, analytics
- ✅ security.secrets, tools
- ✅ productivity.cli_tools, shell_config

**Safety Features:**
- Creates backup snapshot before updating
- Updates in dependency order
- Validates system after updates
- Safe to run multiple times

---

### 🔍 **Preview Updates First (Dry-Run)**
```bash
make update-all-dry-run
```
Shows what would be updated without making changes.

---

### 🎯 **Selective Updates**

#### Update Only Homebrew Packages
```bash
make update-homebrew
```
Updates: base, infrastructure, data, security, productivity modules

#### Update Only Programming Languages
```bash
make update-languages
```
Updates: Python, Node.js, Rust, Go packages

#### Brewfile Maintenance
```bash
make brewfile-maintenance
```
Monthly maintenance routine: update, check, audit, snapshot

---

## Manual Update Commands

If you prefer manual control:

### Base System (Homebrew)
```bash
brew update
brew upgrade
brew cleanup
```

### Python Packages
```bash
pip3 list --outdated
pip3 install --upgrade <package-name>
```

### Node.js Packages
```bash
npm outdated -g
npm update -g
```

### Rust Toolchain
```bash
rustup update
```

### Go
```bash
brew upgrade go
```

---

## Update Schedule

### **Daily** (Automated)
```bash
brew update && brew upgrade --quiet
```
Quick security updates only

### **Weekly** (5 minutes)
```bash
make update-languages
```
Update Python, Node.js, Rust, Go

### **Monthly** (15 minutes) ⭐ **RECOMMENDED**
```bash
make update-all
```
Comprehensive update of all modules

### **Quarterly** (30 minutes)
```bash
make update-all
machine-setup setup --profile genesis-startup  # Full refresh
```

---

## Safety Checklist

### Before Updating ✅
- [ ] Check system status: `machine-setup doctor`
- [ ] Review what will update: `make update-all-dry-run`
- [ ] Backup created automatically by script

### After Updating ✅
- [ ] Validate: `machine-setup doctor`
- [ ] Test tools: `python3 --version`, `node --version`, etc.
- [ ] Check logs at: `.update-backups/snapshot-*.txt`

---

## Troubleshooting

### Update Failed?
```bash
# 1. Check what went wrong
machine-setup doctor

# 2. Try updating categories separately
make update-homebrew  # Start with base packages
make update-languages # Then language packages

# 3. Check logs
ls -lt .update-backups/
```

### Rollback to Previous State
```bash
# View backups
ls -lt .update-backups/

# Restore Homebrew packages from snapshot
# (Manual restore - compare with snapshot file)
cat .update-backups/snapshot-YYYYMMDD_HHMMSS.txt
```

### Skip Problematic Category
```bash
# Skip Python if it's causing issues
./scripts/update-all-modules.sh --skip-python

# Skip multiple categories
./scripts/update-all-modules.sh --skip-python --skip-nodejs
```

---

## FAQ

**Q: How long does `make update-all` take?**
A: Typically 5-15 minutes depending on what needs updating.

**Q: Will this break my development environment?**
A: No. The script:
- Creates backups first
- Updates in safe dependency order
- Only updates to stable versions
- Validates system after updates

**Q: Can I update just one module?**
A: Yes! Use the `--skip-*` flags:
```bash
# Update only Python
./scripts/update-all-modules.sh --skip-homebrew --skip-nodejs --skip-rust --skip-go
```

**Q: What if I need to update system packages (Java, Terraform, Docker)?**
A: These are managed by Homebrew, so `make update-homebrew` handles them.

**Q: Do I need to restart after updates?**
A: Usually no, but some updates (Docker, Kubernetes) may benefit from:
```bash
# Restart Docker
killall Docker && open -a Docker

# Reload shell
exec $SHELL
```

---

## Module to Package Manager Mapping

| Module | Package Manager | Update Command |
|--------|----------------|----------------|
| base.homebrew | Homebrew | `brew update && brew upgrade` |
| base.xcode_tools | Homebrew | `brew upgrade` |
| development.python | pip | `pip3 list --outdated` |
| development.nodejs | npm | `npm update -g` |
| development.go | Homebrew | `brew upgrade go` |
| development.rust | rustup | `rustup update` |
| development.java | Homebrew | `brew upgrade openjdk` |
| infrastructure.* | Homebrew | `brew upgrade` |
| data.* | Homebrew | `brew upgrade` |
| security.* | Homebrew | `brew upgrade` |
| productivity.* | Homebrew | `brew upgrade` |

---

## Next Steps

1. **Run your first update:**
   ```bash
   make update-all-dry-run  # Preview first
   make update-all          # Then update
   ```

2. **Schedule monthly updates:**
   - Add to calendar: "Machine Setup Monthly Updates"
   - Run: `make update-all`
   - Takes: ~15 minutes

3. **Monitor for updates:**
   ```bash
   # Check for available updates
   brew outdated
   pip3 list --outdated
   npm outdated -g
   ```

---

## Related Documentation

- [Complete Update Strategy](UPDATE_STRATEGY.md) - Detailed implementation guide
- [Brewfile Maintenance](machine_setup/brewfile-maintenance.sh) - Homebrew-specific updates
- [Makefile](Makefile) - All available make commands

---

**Questions or Issues?**
- Run `machine-setup doctor` for diagnostics
- Check logs: `.update-backups/`
- Review: [UPDATE_STRATEGY.md](UPDATE_STRATEGY.md)

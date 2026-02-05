# Module Update Strategy - Best Practices

## Current State Analysis

The machine-setup system **does not currently have a built-in `update` command**. Modules are managed through their respective package managers:

- **base.homebrew** → Homebrew (brew)
- **development.python** → pip/pip3
- **development.nodejs** → npm/yarn/pnpm
- **development.go** → go install
- **development.rust** → rustup
- **development.java** → Homebrew/SDKMAN
- **infrastructure.docker** → Homebrew
- **infrastructure.kubernetes** → Homebrew
- **infrastructure.terraform** → Homebrew
- **data.databases** → Homebrew
- **security.tools** → Homebrew
- **productivity.cli_tools** → Homebrew

## Best Practice Update Approaches

### Option 1: Package Manager-Specific Updates (RECOMMENDED)

This approach respects the modular architecture and provides fine-grained control.

#### 1.1 Update Homebrew-Managed Packages (Base, Infrastructure, Security, Productivity)

```bash
# Update Homebrew itself
brew update

# Upgrade all installed packages
brew upgrade

# Cleanup old versions
brew cleanup

# Or use the existing automation script
./machine_setup/brewfile-maintenance.sh update
./machine_setup/brewfile-maintenance.sh cleanup
```

#### 1.2 Update Python Packages (development.python)

```bash
# List outdated packages
pip3 list --outdated

# Update all packages (use with caution)
pip3 list --outdated --format=json | \
  python3 -c "import json, sys; print('\n'.join([x['name'] for x in json.load(sys.stdin)]))" | \
  xargs -n1 pip3 install -U

# Or update specific packages
pip3 install --upgrade django fastapi flask pytest black flake8 mypy
```

#### 1.3 Update Node.js Packages (development.nodejs)

```bash
# Update npm itself
npm install -g npm@latest

# Update global packages
npm update -g

# Or list and update specific packages
npm outdated -g
npm install -g typescript @nestjs/cli @angular/cli
```

#### 1.4 Update Go Tools (development.go)

```bash
# Update all Go tools
go install $(go list -m all | awk '{print $1"@latest"}')

# Or update Go itself via Homebrew
brew upgrade go
```

#### 1.5 Update Rust (development.rust)

```bash
# Update Rust toolchain
rustup update

# Update Cargo packages
cargo install-update -a  # requires cargo-update
```

#### 1.6 Update Java (development.java)

```bash
# Via Homebrew
brew upgrade openjdk@11 openjdk@17

# Or via SDKMAN (if used)
sdk update
sdk upgrade java
```

---

### Option 2: Comprehensive Update Script (RECOMMENDED FOR IMPLEMENTATION)

Create a new CLI command: `machine-setup update`

**Implementation Plan:**

```python
# Add to machine_setup/cli/main.py

@cli.command()
@click.option('--category', help='Update specific category (base, development, infrastructure, etc.)')
@click.option('--module', help='Update specific module (e.g., development.python)')
@click.option('--dry-run', is_flag=True, help='Show what would be updated')
@click.option('--include-patch', is_flag=True, default=True, help='Include patch updates')
@click.option('--include-minor', is_flag=True, default=True, help='Include minor updates')
@click.option('--include-major', is_flag=False, help='Include major updates (potentially breaking)')
@click.pass_context
def update(ctx, category, module, dry_run, include_patch, include_minor, include_major):
    """
    Update installed modules to their latest stable versions.

    Examples:
        machine-setup update                              # Update all modules
        machine-setup update --category development       # Update all development modules
        machine-setup update --module development.python  # Update only Python
        machine-setup update --dry-run                    # Preview updates
        machine-setup update --include-major              # Include breaking changes
    """
    pass  # Implementation details below
```

**Update Strategy by Module Type:**

```python
# Pseudo-code for update implementation

class ModuleUpdater:
    def update_homebrew_modules(self):
        """Update base, infrastructure, data, security, productivity modules"""
        commands = [
            "brew update",
            "brew upgrade",
            "brew cleanup"
        ]

    def update_python_modules(self):
        """Update development.python"""
        # Read installed packages from profile
        # Compare with latest versions
        # Update respecting version constraints
        pass

    def update_nodejs_modules(self):
        """Update development.nodejs"""
        commands = [
            "npm update -g",
            "npm install -g typescript@latest @nestjs/cli@latest"
        ]

    def update_go_modules(self):
        """Update development.go"""
        commands = ["brew upgrade go"]

    def update_rust_modules(self):
        """Update development.rust"""
        commands = ["rustup update"]

    def update_all(self):
        """Update all modules in dependency order"""
        self.update_homebrew_modules()
        self.update_python_modules()
        self.update_nodejs_modules()
        self.update_go_modules()
        self.update_rust_modules()
```

---

### Option 3: Re-run Setup with Latest Profiles

The safest approach for major updates:

```bash
# This ensures version constraints in profiles are respected
machine-setup setup --profile genesis-startup

# Or with dry-run to see what would change
machine-setup setup --profile genesis-startup --dry-run
```

**Pros:**
- Respects version pinning in profile configurations
- Validates dependencies
- Includes rollback capability
- Enterprise-safe

**Cons:**
- May reinstall already-installed packages
- Slower than targeted updates

---

## Recommended Update Schedule

### Daily Updates (Automated)
```bash
# Quick security updates only
brew update && brew upgrade --quiet
```

### Weekly Updates (Manual)
```bash
# Language-specific updates
./scripts/update-languages.sh
```

### Monthly Updates (Comprehensive)
```bash
# Use existing brewfile maintenance
./machine_setup/brewfile-maintenance.sh monthly

# Plus language package managers
pip3 list --outdated
npm outdated -g
rustup check
```

### Quarterly Updates (Full Refresh)
```bash
# Re-run complete setup with latest profiles
machine-setup setup --profile genesis-startup

# Or use quarterly maintenance
./machine_setup/brewfile-maintenance.sh quarterly
```

---

## Implementation Priority

### Phase 1: Immediate (No Code Changes Required)
1. Use `brewfile-maintenance.sh update` for Homebrew packages ✅
2. Manual language package manager updates (see Option 1)
3. Document update procedures

### Phase 2: Short-term (1-2 weeks)
1. Create wrapper script `scripts/update-all-modules.sh`:
   ```bash
   #!/usr/bin/env bash
   # Update all module types

   echo "Updating Homebrew packages..."
   brew update && brew upgrade

   echo "Updating Python packages..."
   pip3 list --outdated | tail -n +3 | cut -d ' ' -f 1 | xargs -n1 pip3 install -U

   echo "Updating Node.js packages..."
   npm update -g

   echo "Updating Rust..."
   rustup update

   echo "Update complete!"
   ```

2. Add to Makefile:
   ```makefile
   .PHONY: update-all
   update-all:
   	@./scripts/update-all-modules.sh
   ```

### Phase 3: Long-term (Future Enhancement)
1. Implement `machine-setup update` CLI command
2. Add version tracking and change detection
3. Integrate with rollback system
4. Add update notifications and scheduling

---

## Safety Considerations

### Before Updating
✅ **Create backup of current state**
```bash
./machine_setup/brewfile-maintenance.sh snapshot
```

✅ **Check for breaking changes**
```bash
machine-setup doctor
brew outdated
pip3 list --outdated
```

✅ **Review change logs for major updates**

### During Updates
✅ **Update in dependency order**: base → languages → tools
✅ **Test after each category**
✅ **Use dry-run mode first**

### After Updates
✅ **Validate installation**
```bash
machine-setup doctor
machine-setup validate genesis-startup
```

✅ **Run smoke tests**
```bash
python3 --version
node --version
go version
rustc --version
```

---

## Quick Reference

| What to Update | Command |
|----------------|---------|
| **Everything (Homebrew only)** | `./machine_setup/brewfile-maintenance.sh update` |
| **Base system** | `brew upgrade` |
| **Python packages** | `pip3 list --outdated \| tail -n +3 \| cut -d ' ' -f 1 \| xargs -n1 pip3 install -U` |
| **Node.js packages** | `npm update -g` |
| **Go** | `brew upgrade go` |
| **Rust** | `rustup update` |
| **Java** | `brew upgrade openjdk` |
| **Full system refresh** | `machine-setup setup --profile genesis-startup` |

---

## Next Steps

1. **Immediate Action**: Use `brewfile-maintenance.sh update` for Homebrew packages
2. **Document Process**: Create runbook for team members
3. **Schedule Updates**: Add to calendar (monthly comprehensive, quarterly full refresh)
4. **Feature Request**: Create GitHub issue for `machine-setup update` command
5. **Automation**: Consider CI/CD pipeline for update validation

---

## Related Documentation

- [Brewfile Maintenance Script](machine_setup/brewfile-maintenance.sh)
- [Profile Configuration](machine_setup/config/profiles/)
- [Module Dependencies](machine_setup/core/dependency_resolver.py)
- [Rollback System](machine_setup/core/rollback_manager.py)

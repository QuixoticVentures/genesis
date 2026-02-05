#!/usr/bin/env bash
# ============================================================
# Update All Modules Script
# ============================================================
# Purpose: Update all installed modules to latest stable versions
# Usage: ./scripts/update-all-modules.sh [options]

set -euo pipefail

# Colors for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly CYAN='\033[0;36m'
readonly NC='\033[0m' # No Color

# Script configuration
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
DRY_RUN="${DRY_RUN:-false}"
SKIP_HOMEBREW="${SKIP_HOMEBREW:-false}"
SKIP_PYTHON="${SKIP_PYTHON:-false}"
SKIP_NODEJS="${SKIP_NODEJS:-false}"
SKIP_RUST="${SKIP_RUST:-false}"
SKIP_GO="${SKIP_GO:-false}"

# ============================================================
# HELPER FUNCTIONS
# ============================================================

info() {
    echo -e "${BLUE}ℹ${NC} $*"
}

success() {
    echo -e "${GREEN}✓${NC} $*"
}

warning() {
    echo -e "${YELLOW}⚠${NC} $*"
}

error() {
    echo -e "${RED}✗${NC} $*" >&2
}

print_section() {
    echo ""
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}$*${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# ============================================================
# UPDATE FUNCTIONS
# ============================================================

create_backup() {
    print_section "Creating System Snapshot"

    local backup_dir="${PROJECT_ROOT}/.update-backups"
    local backup_name="snapshot-$(date '+%Y%m%d_%H%M%S')"

    mkdir -p "${backup_dir}"

    info "Creating version snapshot..."

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would create backup at: ${backup_dir}/${backup_name}"
        return 0
    fi

    {
        echo "=== System Snapshot: $(date) ==="
        echo ""

        echo "=== Homebrew Packages ==="
        brew list --versions 2>/dev/null || echo "Homebrew not available"
        echo ""

        echo "=== Python Packages ==="
        pip3 list --format=freeze 2>/dev/null || echo "pip3 not available"
        echo ""

        echo "=== Node.js Global Packages ==="
        npm list -g --depth=0 2>/dev/null || echo "npm not available"
        echo ""

        echo "=== Rust Toolchain ==="
        rustup show 2>/dev/null || echo "rustup not available"
        echo ""

        echo "=== Go Version ==="
        go version 2>/dev/null || echo "go not available"
        echo ""
    } > "${backup_dir}/${backup_name}.txt"

    success "Snapshot saved to: ${backup_dir}/${backup_name}.txt"
}

update_homebrew() {
    if [[ "${SKIP_HOMEBREW}" == "true" ]]; then
        warning "Skipping Homebrew updates (SKIP_HOMEBREW=true)"
        return 0
    fi

    print_section "Updating Homebrew Packages"

    if ! command_exists brew; then
        warning "Homebrew not installed, skipping"
        return 0
    fi

    info "Modules updated: base.homebrew, base.xcode_tools, infrastructure.*, data.*, security.*, productivity.*"
    echo ""

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would update Homebrew and all packages"
        info "[DRY RUN] Would run: brew update && brew upgrade && brew cleanup"
        return 0
    fi

    info "Updating Homebrew..."
    brew update

    echo ""
    info "Checking for outdated packages..."
    local outdated_count
    outdated_count=$(brew outdated | wc -l | tr -d ' ')

    if [[ "${outdated_count}" -gt 0 ]]; then
        info "Found ${outdated_count} packages to upgrade:"
        brew outdated
        echo ""

        info "Upgrading packages..."
        brew upgrade

        echo ""
        info "Cleaning up old versions..."
        brew cleanup

        success "Homebrew packages updated successfully!"
    else
        success "All Homebrew packages are up to date!"
    fi
}

update_python() {
    if [[ "${SKIP_PYTHON}" == "true" ]]; then
        warning "Skipping Python updates (SKIP_PYTHON=true)"
        return 0
    fi

    print_section "Updating Python Packages"

    if ! command_exists pip3; then
        warning "pip3 not installed, skipping"
        return 0
    fi

    info "Module updated: development.python"
    echo ""

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would check for outdated Python packages"
        pip3 list --outdated 2>/dev/null || true
        return 0
    fi

    info "Checking for outdated packages..."
    local outdated_packages
    outdated_packages=$(pip3 list --outdated --format=columns 2>/dev/null | tail -n +3 || echo "")

    if [[ -n "${outdated_packages}" ]]; then
        echo "${outdated_packages}"
        echo ""

        warning "Python package updates can break dependencies."
        warning "Consider using virtual environments for project-specific packages."
        echo ""

        info "Updating pip itself..."
        pip3 install --upgrade pip --break-system-packages 2>/dev/null || pip3 install --upgrade pip --user 2>/dev/null || {
            warning "Could not update pip (externally managed environment)"
            info "Consider using: brew upgrade python@3.14"
        }

        # Only update commonly safe packages
        local safe_packages=(
            "setuptools"
            "wheel"
            "pytest"
            "pytest-cov"
            "black"
            "flake8"
            "mypy"
        )

        info "Updating development tools..."
        local updated_count=0
        for package in "${safe_packages[@]}"; do
            if pip3 show "${package}" &>/dev/null; then
                if pip3 install --upgrade "${package}" --break-system-packages 2>/dev/null || \
                   pip3 install --upgrade "${package}" --user 2>/dev/null; then
                    ((updated_count++))
                fi
            fi
        done

        if [[ ${updated_count} -gt 0 ]]; then
            success "Updated ${updated_count} Python development tools"
        else
            info "Python packages managed via Homebrew - use 'brew upgrade python@3.14'"
        fi

        success "Python development tools updated!"
        warning "For application packages (django, fastapi, etc.), update per-project"
    else
        success "All Python packages are up to date!"
    fi
}

update_nodejs() {
    if [[ "${SKIP_NODEJS}" == "true" ]]; then
        warning "Skipping Node.js updates (SKIP_NODEJS=true)"
        return 0
    fi

    print_section "Updating Node.js Packages"

    if ! command_exists npm; then
        warning "npm not installed, skipping"
        return 0
    fi

    info "Module updated: development.nodejs"
    echo ""

    # Check Node.js version compatibility
    local node_version
    node_version="$(node --version 2>/dev/null | sed 's/v//' | cut -d. -f1)"

    if [[ -n "${node_version}" ]] && [[ "${node_version}" -lt 20 ]]; then
        warning "Node.js v${node_version} is outdated (npm recommends v20+)"
        info "Run 'make update-nodejs' to update to latest LTS"
        echo ""
    fi

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would check for outdated global packages"
        npm outdated -g 2>/dev/null || true
        return 0
    fi

    info "Checking for outdated global packages..."
    npm outdated -g 2>/dev/null || true

    echo ""
    info "Updating npm itself..."
    npm install -g npm@latest 2>&1 | grep -v "warn cli" || true

    echo ""
    info "Updating global packages..."
    npm update -g 2>&1 | grep -v "warn cli" || true

    success "Node.js global packages updated!"

    # Show version compatibility hint if needed
    if [[ -n "${node_version}" ]] && [[ "${node_version}" -lt 20 ]]; then
        echo ""
        info "💡 Tip: Update Node.js for better compatibility:"
        echo "       make update-nodejs"
    fi
}

update_rust() {
    if [[ "${SKIP_RUST}" == "true" ]]; then
        warning "Skipping Rust updates (SKIP_RUST=true)"
        return 0
    fi

    print_section "Updating Rust Toolchain"

    if ! command_exists rustup; then
        warning "rustup not installed, skipping"
        return 0
    fi

    info "Module updated: development.rust"
    echo ""

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would update Rust toolchain"
        rustup check 2>/dev/null || true
        return 0
    fi

    info "Checking for updates..."
    rustup check 2>/dev/null || true

    echo ""
    info "Updating Rust toolchain..."
    rustup update

    success "Rust toolchain updated!"
}

update_go() {
    if [[ "${SKIP_GO}" == "true" ]]; then
        warning "Skipping Go updates (SKIP_GO=true)"
        return 0
    fi

    print_section "Updating Go"

    if ! command_exists go; then
        warning "Go not installed, skipping"
        return 0
    fi

    info "Module updated: development.go"
    echo ""

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would check Go version"
        go version 2>/dev/null || true
        return 0
    fi

    local current_version
    current_version=$(go version | awk '{print $3}')
    info "Current Go version: ${current_version}"

    if command_exists brew; then
        info "Checking for Go updates via Homebrew..."
        brew upgrade go 2>/dev/null || info "Go is up to date"
    else
        info "Go is managed via Homebrew - run brew upgrade go"
    fi

    success "Go update check complete!"
}

validate_system() {
    print_section "Validating System After Updates"

    info "Checking tool versions..."
    echo ""

    # Check each tool
    local tools=(
        "brew:brew --version"
        "python3:python3 --version"
        "pip3:pip3 --version"
        "node:node --version"
        "npm:npm --version"
        "go:go version"
        "rustc:rustc --version"
        "cargo:cargo --version"
    )

    for tool_info in "${tools[@]}"; do
        local tool="${tool_info%%:*}"
        local cmd="${tool_info#*:}"

        if command_exists "${tool}"; then
            local version
            version=$(eval "${cmd}" 2>/dev/null | head -1)
            success "${tool}: ${version}"
        else
            warning "${tool}: Not installed"
        fi
    done

    echo ""

    # Run machine-setup doctor if available
    if command_exists machine-setup; then
        info "Running machine-setup doctor..."
        machine-setup doctor || warning "Doctor found some issues"
    fi

    success "System validation complete!"
}

# ============================================================
# MAIN
# ============================================================

show_help() {
    cat << EOF
${CYAN}Update All Modules${NC}

${BLUE}Usage:${NC}
  $(basename "$0") [options]

${BLUE}Options:${NC}
  --dry-run              Show what would be updated without making changes
  --skip-homebrew        Skip Homebrew updates
  --skip-python          Skip Python package updates
  --skip-nodejs          Skip Node.js package updates
  --skip-rust            Skip Rust toolchain updates
  --skip-go              Skip Go updates
  --help, -h             Show this help message

${BLUE}Environment Variables:${NC}
  DRY_RUN=true           Enable dry-run mode
  SKIP_HOMEBREW=true     Skip Homebrew updates
  SKIP_PYTHON=true       Skip Python updates
  SKIP_NODEJS=true       Skip Node.js updates
  SKIP_RUST=true         Skip Rust updates
  SKIP_GO=true           Skip Go updates

${BLUE}Examples:${NC}
  $(basename "$0")                    # Update everything
  $(basename "$0") --dry-run          # Preview updates
  $(basename "$0") --skip-python      # Update everything except Python
  DRY_RUN=true $(basename "$0")       # Dry run via environment variable

${BLUE}Safety:${NC}
  • Creates backup snapshot before updates
  • Updates in dependency order
  • Validates system after updates
  • Safe to run multiple times (idempotent)

EOF
}

main() {
    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --dry-run)
                DRY_RUN=true
                shift
                ;;
            --skip-homebrew)
                SKIP_HOMEBREW=true
                shift
                ;;
            --skip-python)
                SKIP_PYTHON=true
                shift
                ;;
            --skip-nodejs)
                SKIP_NODEJS=true
                shift
                ;;
            --skip-rust)
                SKIP_RUST=true
                shift
                ;;
            --skip-go)
                SKIP_GO=true
                shift
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            *)
                error "Unknown option: $1"
                echo ""
                show_help
                exit 1
                ;;
        esac
    done

    # Show mode
    if [[ "${DRY_RUN}" == "true" ]]; then
        warning "═══════════════════════════════════════════════════"
        warning "              DRY RUN MODE ENABLED"
        warning "          No changes will be made"
        warning "═══════════════════════════════════════════════════"
    fi

    # Header
    print_section "Machine Setup - Update All Modules"
    info "Started at: $(date)"
    echo ""

    # Create backup
    create_backup

    # Update each category
    update_homebrew
    update_python
    update_nodejs
    update_rust
    update_go

    # Validate
    validate_system

    # Summary
    print_section "Update Complete"
    success "All modules have been updated successfully!"
    success "Completed at: $(date)"
    echo ""

    info "Next steps:"
    echo "  1. Review the changes above"
    echo "  2. Test your development environment"
    echo "  3. Run 'machine-setup doctor' for detailed validation"
    echo "  4. Check backup at: ${PROJECT_ROOT}/.update-backups/"
    echo ""
}

# Run main function
main "$@"

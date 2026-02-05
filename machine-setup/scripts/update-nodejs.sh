#!/usr/bin/env bash
# ============================================================
# Node.js Version Manager - Idempotent Update Script
# ============================================================
# Purpose: Safely update Node.js to target version using Volta
# Usage: ./scripts/update-nodejs.sh [options]
# Location: /Users/awaddell/git/home/genesis/machine-setup/scripts

set -euo pipefail

# Colors for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly CYAN='\033[0;36m'
readonly NC='\033[0m' # No Color

# Configuration
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
NODE_TARGET_VERSION="${NODE_TARGET_VERSION:-20}"  # LTS version
DRY_RUN="${DRY_RUN:-false}"
FORCE="${FORCE:-false}"

# Version comparison result
VERSION_NEEDS_UPDATE=false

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
# VERSION COMPARISON
# ============================================================

get_major_version() {
    local version="$1"
    # Remove 'v' prefix and extract major version
    echo "${version#v}" | cut -d. -f1
}

version_lt() {
    # Compare two version numbers (major version only)
    local ver1="$1"
    local ver2="$2"

    local major1=$(get_major_version "$ver1")
    local major2=$(get_major_version "$ver2")

    [[ "$major1" -lt "$major2" ]]
}

check_version_status() {
    local current_version="$1"
    local target_version="$2"

    local current_major=$(get_major_version "$current_version")
    local target_major=$(get_major_version "$target_version")

    if [[ "$current_major" -lt "$target_major" ]]; then
        VERSION_NEEDS_UPDATE=true
        return 0
    elif [[ "$current_major" -eq "$target_major" ]]; then
        VERSION_NEEDS_UPDATE=false
        return 1
    else
        # Current is newer than target
        VERSION_NEEDS_UPDATE=false
        return 2
    fi
}

# ============================================================
# NODE.JS DETECTION
# ============================================================

detect_nodejs_manager() {
    print_section "Detecting Node.js Environment"

    local node_path
    node_path="$(which node 2>/dev/null || echo "")"

    if [[ -z "$node_path" ]]; then
        error "Node.js not installed"
        return 1
    fi

    info "Node.js path: ${node_path}"

    if [[ "$node_path" == *".volta"* ]]; then
        success "Detected: Volta (Node.js version manager)"
        return 0
    elif [[ "$node_path" == *"homebrew"* ]] || [[ "$node_path" == *"/opt/"* ]]; then
        success "Detected: Homebrew"
        return 0
    elif [[ "$node_path" == *".nvm"* ]]; then
        success "Detected: NVM (Node Version Manager)"
        return 0
    else
        warning "Detected: System installation"
        return 0
    fi
}

# ============================================================
# VERSION CHECK (IDEMPOTENT)
# ============================================================

check_current_version() {
    print_section "Checking Current Node.js Version"

    if ! command_exists node; then
        error "Node.js is not installed"
        return 1
    fi

    local current_version
    current_version="$(node --version 2>/dev/null || echo "unknown")"

    info "Current version: ${current_version}"
    info "Target version: v${NODE_TARGET_VERSION}.x (LTS)"

    check_version_status "$current_version" "v${NODE_TARGET_VERSION}"
    local status=$?

    if [[ $status -eq 0 ]]; then
        warning "Update needed: ${current_version} → v${NODE_TARGET_VERSION}.x"
        return 0
    elif [[ $status -eq 1 ]]; then
        success "Already on target version: ${current_version}"
        return 1
    else
        success "Already on newer version: ${current_version} (target: v${NODE_TARGET_VERSION}.x)"
        info "No update needed"
        return 1
    fi
}

# ============================================================
# BACKUP CURRENT STATE
# ============================================================

backup_current_state() {
    print_section "Creating Backup"

    local backup_dir="${PROJECT_ROOT}/.nodejs-backups"
    local backup_name="nodejs-state-$(date '+%Y%m%d_%H%M%S')"
    local backup_path="${backup_dir}/${backup_name}.txt"

    mkdir -p "${backup_dir}"

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would create backup at: ${backup_path}"
        return 0
    fi

    {
        echo "=== Node.js State Backup: $(date) ==="
        echo ""
        echo "Node.js Version:"
        node --version 2>/dev/null || echo "Not available"
        echo ""
        echo "npm Version:"
        npm --version 2>/dev/null || echo "Not available"
        echo ""
        echo "Node.js Path:"
        which node 2>/dev/null || echo "Not found"
        echo ""

        if command_exists volta; then
            echo "Volta Version:"
            volta --version 2>/dev/null || echo "Not available"
            echo ""
            echo "Volta Toolchain:"
            volta list all 2>/dev/null || echo "Not available"
            echo ""
        fi

        echo "Global npm Packages:"
        npm list -g --depth=0 2>/dev/null || echo "Not available"
        echo ""

    } > "${backup_path}"

    # Keep only last 10 backups
    find "${backup_dir}" -name "nodejs-state-*.txt" -type f | sort -r | tail -n +11 | xargs rm -f 2>/dev/null || true

    success "Backup saved: ${backup_path}"
}

# ============================================================
# UPDATE VIA VOLTA (IDEMPOTENT)
# ============================================================

update_via_volta() {
    print_section "Updating Node.js via Volta"

    if ! command_exists volta; then
        error "Volta is not installed"
        info "Install Volta first: curl https://get.volta.sh | bash"
        return 1
    fi

    local current_version
    current_version="$(node --version 2>/dev/null || echo "unknown")"

    info "Installing Node.js v${NODE_TARGET_VERSION} via Volta..."

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would run: volta install node@${NODE_TARGET_VERSION}"
        info "[DRY RUN] This would install the latest v${NODE_TARGET_VERSION}.x version"
        return 0
    fi

    # Volta install is idempotent - it won't reinstall if already at target version
    if volta install "node@${NODE_TARGET_VERSION}"; then
        success "Node.js v${NODE_TARGET_VERSION} installed successfully"

        # Verify installation
        local new_version
        new_version="$(node --version 2>/dev/null || echo "unknown")"

        if [[ "$new_version" != "$current_version" ]]; then
            success "Version changed: ${current_version} → ${new_version}"
        else
            info "Version unchanged: ${new_version} (already up to date)"
        fi

        return 0
    else
        error "Failed to install Node.js v${NODE_TARGET_VERSION}"
        return 1
    fi
}

# ============================================================
# UPDATE VIA HOMEBREW (IDEMPOTENT)
# ============================================================

update_via_homebrew() {
    print_section "Updating Node.js via Homebrew"

    if ! command_exists brew; then
        error "Homebrew is not installed"
        return 1
    fi

    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Would run: brew upgrade node@${NODE_TARGET_VERSION}"
        return 0
    fi

    # Check if node@XX formula exists
    if brew info "node@${NODE_TARGET_VERSION}" &>/dev/null; then
        info "Upgrading node@${NODE_TARGET_VERSION}..."
        brew upgrade "node@${NODE_TARGET_VERSION}" || brew install "node@${NODE_TARGET_VERSION}"
    else
        # Install latest node
        info "Installing latest Node.js..."
        brew upgrade node || brew install node
    fi

    success "Node.js updated via Homebrew"
}

# ============================================================
# VERIFY INSTALLATION
# ============================================================

verify_installation() {
    print_section "Verifying Installation"

    # In dry-run mode, skip actual verification
    if [[ "${DRY_RUN}" == "true" ]]; then
        info "[DRY RUN] Verification skipped in dry-run mode"
        success "Would verify Node.js and npm versions after update"
        return 0
    fi

    info "Checking Node.js..."
    if node --version; then
        success "Node.js: $(node --version)"
    else
        error "Node.js verification failed"
        return 1
    fi

    echo ""
    info "Checking npm..."
    local npm_version
    npm_version="$(npm --version 2>&1 | head -1 | grep -o '[0-9]\+\.[0-9]\+\.[0-9]\+' || echo "unknown")"
    if [[ "$npm_version" != "unknown" ]]; then
        success "npm: $npm_version"
    else
        error "npm verification failed"
        return 1
    fi

    echo ""
    info "Checking for compatibility warnings..."
    local npm_output
    npm_output="$(npm --version 2>&1)"

    if echo "$npm_output" | grep -q "does not support"; then
        warning "Compatibility warning detected"
        info "This is expected - npm will be compatible after Node.js update"
        info "Recommended: npm install -g npm@latest"
    else
        success "No compatibility warnings"
    fi

    return 0
}

# ============================================================
# MAIN UPDATE LOGIC (IDEMPOTENT)
# ============================================================

update_nodejs() {
    local node_path
    node_path="$(which node 2>/dev/null || echo "")"

    # Determine which package manager to use
    if [[ "$node_path" == *".volta"* ]]; then
        update_via_volta
    elif [[ "$node_path" == *"homebrew"* ]] || [[ "$node_path" == *"/opt/"* ]]; then
        update_via_homebrew
    else
        error "Unable to determine Node.js package manager"
        info "Node.js path: ${node_path}"
        info "Please update manually or install Volta"
        return 1
    fi
}

# ============================================================
# HELP
# ============================================================

show_help() {
    cat << EOF
${CYAN}Node.js Version Manager - Idempotent Update${NC}

${BLUE}Usage:${NC}
  $(basename "$0") [options]

${BLUE}Options:${NC}
  --target VERSION       Target Node.js major version (default: 20)
  --dry-run              Show what would be updated without making changes
  --force                Force update even if version is up to date
  --help, -h             Show this help message

${BLUE}Environment Variables:${NC}
  NODE_TARGET_VERSION    Target Node.js major version (default: 20)
  DRY_RUN=true           Enable dry-run mode
  FORCE=true             Force update

${BLUE}Examples:${NC}
  $(basename "$0")                    # Update to Node.js 20 (LTS)
  $(basename "$0") --target 22        # Update to Node.js 22
  $(basename "$0") --dry-run          # Preview update
  $(basename "$0") --force            # Force update even if up to date
  NODE_TARGET_VERSION=22 $(basename "$0")  # Via environment variable

${BLUE}Idempotent Behavior:${NC}
  • Checks current version before updating
  • Only updates if current version < target version
  • Safe to run multiple times
  • Creates backup before each update
  • Works with Volta and Homebrew

${BLUE}Supported Package Managers:${NC}
  • Volta (recommended)
  • Homebrew
  • NVM (detection only)

EOF
}

# ============================================================
# MAIN
# ============================================================

main() {
    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --target)
                export NODE_TARGET_VERSION="$2"
                shift 2
                ;;
            --dry-run)
                DRY_RUN=true
                shift
                ;;
            --force)
                FORCE=true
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
    print_section "Node.js Version Manager - Idempotent Update"
    info "Target: Node.js v${NODE_TARGET_VERSION}.x LTS"
    info "Started at: $(date)"
    echo ""

    # Step 1: Detect environment
    if ! detect_nodejs_manager; then
        exit 1
    fi

    # Step 2: Check version (idempotent check)
    if ! check_current_version; then
        if [[ "${FORCE}" != "true" ]]; then
            success "Node.js is already up to date or newer than target!"
            info "Current: $(node --version)"
            info "Target: v${NODE_TARGET_VERSION}.x"
            echo ""
            info "Use --force to update anyway"
            exit 0
        else
            warning "FORCE mode: Proceeding with update despite version check"
        fi
    fi

    # Step 3: Backup current state
    backup_current_state

    # Step 4: Update Node.js
    if ! update_nodejs; then
        error "Update failed"
        exit 1
    fi

    # Step 5: Verify installation
    if ! verify_installation; then
        warning "Installation completed but verification found issues"
        exit 1
    fi

    # Success summary
    print_section "Update Complete"
    success "Node.js has been updated successfully!"
    success "Completed at: $(date)"
    echo ""

    info "Current versions:"
    echo "  Node.js: $(node --version)"
    echo "  npm: $(npm --version 2>&1 | head -1 | grep -v "warn" || npm --version 2>&1 | head -1)"
    echo ""

    info "Next steps:"
    echo "  1. Verify in a new terminal: node --version"
    echo "  2. Check npm compatibility: npm --version"
    echo "  3. Update npm if needed: npm install -g npm@latest"
    echo "  4. Test your applications"
    echo ""
}

# Run main function
main "$@"

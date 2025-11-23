#!/usr/bin/env bash
# ============================================================
# Brewfile Maintenance Script
# ============================================================
# Purpose: Automate best practices for Brewfile maintenance
# Usage: ./brewfile-maintenance.sh [command] [options]
# Location: Should be in same directory as Brewfile

set -euo pipefail

# ============================================================
# CONFIGURATION
# ============================================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BREWFILE="${SCRIPT_DIR}/Brewfile"
LOCKFILE="${SCRIPT_DIR}/Brewfile.lock"
BACKUP_DIR="${SCRIPT_DIR}/.brew-backups"
LOG_FILE="${SCRIPT_DIR}/brewfile-maintenance.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

log() {
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[${timestamp}] $*" | tee -a "${LOG_FILE}"
}

info() {
    echo -e "${BLUE}ℹ${NC} $*"
    log "INFO: $*"
}

success() {
    echo -e "${GREEN}✓${NC} $*"
    log "SUCCESS: $*"
}

warning() {
    echo -e "${YELLOW}⚠${NC} $*"
    log "WARNING: $*"
}

error() {
    echo -e "${RED}✗${NC} $*" >&2
    log "ERROR: $*"
}

confirm() {
    local prompt="$1"
    local default="${2:-n}"
    local response

    if [[ "${default}" == "y" ]]; then
        prompt="${prompt} [Y/n] "
    else
        prompt="${prompt} [y/N] "
    fi

    read -r -p "$(echo -e "${CYAN}?${NC} ${prompt}")" response
    response=${response:-${default}}

    [[ "${response}" =~ ^[Yy]$ ]]
}

check_prerequisites() {
    if ! command -v brew &> /dev/null; then
        error "Homebrew is not installed. Please install it first."
        echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi

    if [[ ! -f "${BREWFILE}" ]]; then
        error "Brewfile not found at: ${BREWFILE}"
        exit 1
    fi

    # Create backup directory if it doesn't exist
    mkdir -p "${BACKUP_DIR}"
}

create_backup() {
    local backup_name="Brewfile.backup.$(date '+%Y%m%d_%H%M%S')"
    local backup_path="${BACKUP_DIR}/${backup_name}"

    info "Creating backup: ${backup_name}"
    cp "${BREWFILE}" "${backup_path}"

    # Keep only last 10 backups
    ls -t "${BACKUP_DIR}"/Brewfile.backup.* 2>/dev/null | tail -n +11 | xargs rm -f 2>/dev/null || true

    success "Backup created: ${backup_path}"
}

# ============================================================
# MAINTENANCE FUNCTIONS
# ============================================================

cmd_check() {
    info "Checking Brewfile for missing packages..."
    echo ""

    if brew bundle check --file="${BREWFILE}"; then
        success "All packages from Brewfile are installed!"
    else
        warning "Some packages are missing. Run 'brew bundle install' to install them."
        return 1
    fi
}

cmd_update() {
    info "Updating Homebrew and upgrading packages..."
    echo ""

    brew update
    echo ""
    brew upgrade
    echo ""

    success "Update complete!"

    if confirm "Run bundle check to verify Brewfile?"; then
        echo ""
        cmd_check
    fi
}

cmd_install() {
    info "Installing packages from Brewfile..."
    echo ""

    if confirm "This will install all missing packages. Continue?" "y"; then
        brew bundle install --file="${BREWFILE}"
        echo ""
        success "Installation complete!"
    else
        info "Installation cancelled."
    fi
}

cmd_cleanup() {
    warning "This will remove packages NOT in the Brewfile and clean up old versions."
    echo ""

    if confirm "Show what would be removed?" "y"; then
        echo ""
        info "Packages that would be removed:"
        brew bundle cleanup --file="${BREWFILE}" || true
        echo ""
    fi

    if confirm "Proceed with cleanup?" "n"; then
        create_backup
        brew bundle cleanup --file="${BREWFILE}" --force
        echo ""
        brew cleanup
        echo ""
        success "Cleanup complete!"
    else
        info "Cleanup cancelled."
    fi
}

cmd_snapshot() {
    info "Creating snapshot of installed packages..."
    echo ""

    # Create version snapshot
    brew list --versions > "${LOCKFILE}"
    success "Version snapshot saved to: ${LOCKFILE}"

    # Show summary
    local formula_count cask_count
    formula_count=$(brew list --formula | wc -l | tr -d ' ')
    cask_count=$(brew list --cask | wc -l | tr -d ' ')

    echo ""
    info "Summary:"
    echo "  Formulae: ${formula_count}"
    echo "  Casks: ${cask_count}"
    echo "  Total: $((formula_count + cask_count))"
}

cmd_regenerate() {
    warning "This will regenerate the Brewfile from currently installed packages."
    echo ""
    info "Your current Brewfile will be backed up first."
    echo ""

    if confirm "Continue?" "n"; then
        create_backup

        local temp_brewfile="${BREWFILE}.new"
        brew bundle dump --file="${temp_brewfile}" --force --describe

        echo ""
        info "New Brewfile generated at: ${temp_brewfile}"
        info "Original Brewfile backed up."
        echo ""
        warning "IMPORTANT: Review the new Brewfile and manually merge:"
        echo "  1. Preserve your header documentation and comments"
        echo "  2. Keep your organizational structure"
        echo "  3. Restore any version pinning (@XX syntax)"
        echo "  4. Add back 'restart_service: :changed' directives"
        echo ""
        info "Compare files with: diff ${BREWFILE} ${temp_brewfile}"
    else
        info "Regenerate cancelled."
    fi
}

cmd_audit() {
    info "Running Homebrew security and quality audit..."
    echo ""

    # Check for vulnerabilities
    info "Checking for known vulnerabilities..."
    brew audit --online --tap=homebrew/core 2>&1 | grep -i "vulnerab" || echo "No critical vulnerabilities found in core."

    echo ""

    # Check for outdated packages
    info "Checking for outdated packages..."
    if outdated=$(brew outdated); then
        if [[ -n "${outdated}" ]]; then
            echo "${outdated}"
            echo ""
            warning "Some packages are outdated. Run 'update' command to upgrade."
        else
            success "All packages are up to date!"
        fi
    else
        success "All packages are up to date!"
    fi

    echo ""

    # Check for deprecated packages
    info "Checking for deprecated/disabled formulae..."
    if deprecated=$(brew info --json=v2 --installed | jq -r '.formulae[] | select(.deprecated == true or .disabled == true) | .name' 2>/dev/null); then
        if [[ -n "${deprecated}" ]]; then
            echo "${deprecated}"
            warning "Consider finding alternatives for deprecated packages."
        else
            success "No deprecated packages found!"
        fi
    fi
}

cmd_validate() {
    info "Validating Brewfile syntax and availability..."
    echo ""

    # Check if file is valid
    if brew bundle list --file="${BREWFILE}" &>/dev/null; then
        success "Brewfile syntax is valid!"
    else
        error "Brewfile has syntax errors!"
        return 1
    fi

    echo ""

    # Check for unavailable formulae/casks
    info "Checking for unavailable packages..."
    local has_errors=0

    while IFS= read -r line; do
        if [[ "${line}" =~ ^brew[[:space:]]+\"([^\"]+)\" ]]; then
            local formula="${BASH_REMATCH[1]}"
            if ! brew info "${formula}" &>/dev/null; then
                error "Formula not found: ${formula}"
                has_errors=1
            fi
        elif [[ "${line}" =~ ^cask[[:space:]]+\"([^\"]+)\" ]]; then
            local cask="${BASH_REMATCH[1]}"
            if ! brew info --cask "${cask}" &>/dev/null; then
                error "Cask not found: ${cask}"
                has_errors=1
            fi
        fi
    done < "${BREWFILE}"

    echo ""
    if [[ ${has_errors} -eq 0 ]]; then
        success "All packages are available!"
    else
        warning "Some packages are not available. Update your Brewfile."
        return 1
    fi
}

cmd_doctor() {
    info "Running Homebrew diagnostics..."
    echo ""

    brew doctor

    echo ""
    success "Diagnostics complete!"
}

cmd_monthly() {
    info "Running monthly maintenance routine..."
    echo ""

    create_backup
    cmd_update
    echo ""
    cmd_check
    echo ""
    cmd_audit
    echo ""
    cmd_snapshot

    echo ""
    success "Monthly maintenance complete!"
}

cmd_quarterly() {
    info "Running quarterly maintenance routine..."
    echo ""

    cmd_monthly
    echo ""

    if confirm "Would you like to regenerate Brewfile for comparison?" "n"; then
        echo ""
        cmd_regenerate
    fi

    echo ""
    success "Quarterly maintenance complete!"
}

cmd_status() {
    info "Brewfile Status Report"
    echo ""

    # File info
    echo -e "${CYAN}Brewfile Location:${NC}"
    echo "  ${BREWFILE}"
    echo ""

    # Last modified
    if [[ -f "${BREWFILE}" ]]; then
        local last_modified
        last_modified=$(stat -f "%Sm" -t "%Y-%m-%d %H:%M:%S" "${BREWFILE}" 2>/dev/null || stat -c "%y" "${BREWFILE}" 2>/dev/null | cut -d'.' -f1)
        echo -e "${CYAN}Last Modified:${NC}"
        echo "  ${last_modified}"
        echo ""
    fi

    # Package counts in Brewfile
    local brew_count cask_count tap_count vscode_count
    brew_count=$(grep -c '^brew ' "${BREWFILE}" || echo "0")
    cask_count=$(grep -c '^cask ' "${BREWFILE}" || echo "0")
    tap_count=$(grep -c '^tap ' "${BREWFILE}" || echo "0")
    vscode_count=$(grep -c '^vscode ' "${BREWFILE}" || echo "0")

    echo -e "${CYAN}Brewfile Contents:${NC}"
    echo "  Taps: ${tap_count}"
    echo "  Formulae: ${brew_count}"
    echo "  Casks: ${cask_count}"
    echo "  VS Code Extensions: ${vscode_count}"
    echo ""

    # Installed packages
    local installed_formula installed_cask
    installed_formula=$(brew list --formula | wc -l | tr -d ' ')
    installed_cask=$(brew list --cask | wc -l | tr -d ' ')

    echo -e "${CYAN}Currently Installed:${NC}"
    echo "  Formulae: ${installed_formula}"
    echo "  Casks: ${installed_cask}"
    echo ""

    # Check status
    if brew bundle check --file="${BREWFILE}" &>/dev/null; then
        success "All Brewfile packages are installed"
    else
        warning "Some Brewfile packages are missing"
    fi

    # Recent backups
    if [[ -d "${BACKUP_DIR}" ]] && [[ -n "$(ls -A "${BACKUP_DIR}" 2>/dev/null)" ]]; then
        echo ""
        echo -e "${CYAN}Recent Backups:${NC}"
        ls -t "${BACKUP_DIR}"/Brewfile.backup.* 2>/dev/null | head -n 3 | while read -r backup; do
            echo "  $(basename "${backup}")"
        done
    fi
}

# ============================================================
# HELP AND USAGE
# ============================================================

show_help() {
    cat << EOF
${CYAN}Brewfile Maintenance Script${NC}

${BLUE}Usage:${NC}
  $(basename "$0") [command]

${BLUE}Commands:${NC}
  ${GREEN}check${NC}         Check if all Brewfile packages are installed
  ${GREEN}install${NC}       Install missing packages from Brewfile
  ${GREEN}update${NC}        Update Homebrew and upgrade all packages
  ${GREEN}cleanup${NC}       Remove packages not in Brewfile and clean old versions
  ${GREEN}snapshot${NC}      Create version snapshot (Brewfile.lock)
  ${GREEN}regenerate${NC}    Generate new Brewfile from installed packages
  ${GREEN}audit${NC}         Check for vulnerabilities and outdated packages
  ${GREEN}validate${NC}      Validate Brewfile syntax and package availability
  ${GREEN}doctor${NC}        Run Homebrew diagnostics
  ${GREEN}status${NC}        Show Brewfile status and statistics

  ${GREEN}monthly${NC}       Run monthly maintenance routine (update, check, audit, snapshot)
  ${GREEN}quarterly${NC}     Run quarterly maintenance routine (monthly + optional regenerate)

  ${GREEN}help${NC}          Show this help message

${BLUE}Examples:${NC}
  $(basename "$0") check          # Check for missing packages
  $(basename "$0") monthly        # Run monthly maintenance
  $(basename "$0") update         # Update and upgrade everything

${BLUE}Files:${NC}
  Brewfile               Main configuration file
  Brewfile.lock          Version snapshot (generated by 'snapshot')
  .brew-backups/         Backup directory (auto-created)
  brewfile-maintenance.log   Operation log

${BLUE}Safety Features:${NC}
  • Automatic backups before destructive operations
  • Confirmation prompts for critical actions
  • Keeps last 10 backups automatically
  • Comprehensive logging of all operations

${BLUE}Recommended Schedule:${NC}
  Monthly:    ./$(basename "$0") monthly
  Quarterly:  ./$(basename "$0") quarterly

EOF
}

# ============================================================
# MAIN
# ============================================================

main() {
    local command="${1:-help}"

    # Help doesn't need prerequisites
    if [[ "${command}" == "help" ]] || [[ "${command}" == "--help" ]] || [[ "${command}" == "-h" ]]; then
        show_help
        exit 0
    fi

    check_prerequisites

    case "${command}" in
        check)
            cmd_check
            ;;
        install)
            cmd_install
            ;;
        update)
            cmd_update
            ;;
        cleanup)
            cmd_cleanup
            ;;
        snapshot)
            cmd_snapshot
            ;;
        regenerate)
            cmd_regenerate
            ;;
        audit)
            cmd_audit
            ;;
        validate)
            cmd_validate
            ;;
        doctor)
            cmd_doctor
            ;;
        status)
            cmd_status
            ;;
        monthly)
            cmd_monthly
            ;;
        quarterly)
            cmd_quarterly
            ;;
        *)
            error "Unknown command: ${command}"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

main "$@"

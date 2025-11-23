#!/usr/bin/env bash
# ============================================================
# Brewfile Maintenance Script
# ============================================================
# Purpose: Automate best practices for Brewfile maintenance
# Usage: ./brewfile-maintenance.sh [command] [options]
# Location: Should be in same directory as Brewfile

# Load common library
CURRENT_SCRIPT_NAME="brewfile-maintenance"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

# ============================================================
# SCRIPT-SPECIFIC CONFIGURATION
# ============================================================
readonly BREWFILE="${BREWFILE:-${SCRIPT_DIR}/Brewfile}"
readonly LOCKFILE="${SCRIPT_DIR}/Brewfile.lock"

# Override backup directory to be local
readonly BREW_BACKUP_DIR="${SCRIPT_DIR}/.brew-backups"
ensure_directory "$BREW_BACKUP_DIR"

# ============================================================
# PREREQUISITE CHECKS
# ============================================================

check_brewfile_prerequisites() {
    info "Checking Brewfile maintenance prerequisites..."

    check_not_root || exit 1
    check_homebrew || exit 1

    if [[ ! -f "${BREWFILE}" ]]; then
        error "Brewfile not found at: ${BREWFILE}"
        error "Set BREWFILE environment variable or run from correct directory"
        exit 1
    fi

    success "Prerequisites met"
}

# ============================================================
# BACKUP FUNCTIONS
# ============================================================

create_brewfile_backup() {
    local backup_name="Brewfile.backup.$(date '+%Y%m%d_%H%M%S')"
    local backup_path="${BREW_BACKUP_DIR}/${backup_name}"

    info "Creating backup: ${backup_name}"
    cp "${BREWFILE}" "${backup_path}"

    # Keep only last 10 backups
    # shellcheck disable=SC2012
    ls -t "${BREW_BACKUP_DIR}"/Brewfile.backup.* 2>/dev/null | tail -n +11 | xargs rm -f 2>/dev/null || true

    success "Backup created: ${backup_path}"
    echo "${backup_path}"
}

# ============================================================
# MAINTENANCE FUNCTIONS
# ============================================================

cmd_check() {
    print_section "Checking Brewfile Packages"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would check Brewfile packages"
        return 0
    fi

    if brew bundle check --file="${BREWFILE}"; then
        success "All packages from Brewfile are installed!"
        return 0
    else
        warning "Some packages are missing. Run 'brew bundle install' to install them."
        return 1
    fi
}

cmd_update() {
    print_section "Updating Homebrew and Packages"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would update Homebrew and upgrade packages"
        return 0
    fi

    info "Updating Homebrew..."
    brew update
    echo ""

    info "Upgrading packages..."
    brew upgrade
    echo ""

    success "Update complete!"

    if confirm "Run bundle check to verify Brewfile?"; then
        echo ""
        cmd_check
    fi
}

cmd_install() {
    print_section "Installing Brewfile Packages"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would install packages from Brewfile"
        return 0
    fi

    if confirm "This will install all missing packages. Continue?" "y"; then
        brew bundle install --file="${BREWFILE}"
        echo ""
        success "Installation complete!"
    else
        info "Installation cancelled."
    fi
}

cmd_cleanup() {
    print_section "Cleaning Up Packages"

    warning "This will remove packages NOT in the Brewfile and clean up old versions."
    echo ""

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would cleanup packages"
        return 0
    fi

    if confirm "Show what would be removed?" "y"; then
        echo ""
        info "Packages that would be removed:"
        brew bundle cleanup --file="${BREWFILE}" || true
        echo ""
    fi

    if confirm "Proceed with cleanup?" "n"; then
        create_brewfile_backup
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
    print_section "Creating Version Snapshot"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would create version snapshot"
        return 0
    fi

    # Create version snapshot
    brew list --versions > "${LOCKFILE}"
    success "Version snapshot saved to: ${LOCKFILE}"

    # Show summary
    local formula_count cask_count
    formula_count=$(brew list --formula 2>/dev/null | wc -l | tr -d ' ')
    cask_count=$(brew list --cask 2>/dev/null | wc -l | tr -d ' ')

    echo ""
    info "Summary:"
    echo "  Formulae: ${formula_count}"
    echo "  Casks: ${cask_count}"
    echo "  Total: $((formula_count + cask_count))"
}

cmd_regenerate() {
    print_section "Regenerating Brewfile"

    warning "This will regenerate the Brewfile from currently installed packages."
    echo ""
    info "Your current Brewfile will be backed up first."
    echo ""

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would regenerate Brewfile"
        return 0
    fi

    if confirm "Continue?" "n"; then
        create_brewfile_backup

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
    print_section "Running Security & Quality Audit"

    # Check for vulnerabilities
    info "Checking for known vulnerabilities..."
    brew audit --online --tap=homebrew/core 2>&1 | grep -i "vulnerab" || echo "No critical vulnerabilities found in core."

    echo ""

    # Check for outdated packages
    info "Checking for outdated packages..."
    if outdated=$(brew outdated 2>/dev/null); then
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
    if command -v jq &>/dev/null; then
        if deprecated=$(brew info --json=v2 --installed 2>/dev/null | jq -r '.formulae[] | select(.deprecated == true or .disabled == true) | .name'); then
            if [[ -n "${deprecated}" ]]; then
                echo "${deprecated}"
                warning "Consider finding alternatives for deprecated packages."
            else
                success "No deprecated packages found!"
            fi
        fi
    else
        warning "jq not installed, skipping deprecated package check"
    fi
}

cmd_validate() {
    print_section "Validating Brewfile"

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
        return 0
    else
        warning "Some packages are not available. Update your Brewfile."
        return 1
    fi
}

cmd_doctor() {
    print_section "Running Homebrew Diagnostics"

    brew doctor

    echo ""
    success "Diagnostics complete!"
}

cmd_monthly() {
    print_section "Monthly Maintenance Routine"

    create_brewfile_backup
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
    print_section "Quarterly Maintenance Routine"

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
    print_section "Brewfile Status Report"

    # File info
    echo -e "${CYAN}Brewfile Location:${NC}"
    echo "  ${BREWFILE}"
    echo ""

    # Last modified
    if [[ -f "${BREWFILE}" ]]; then
        local last_modified
        if [[ "$(uname)" == "Darwin" ]]; then
            last_modified=$(stat -f "%Sm" -t "%Y-%m-%d %H:%M:%S" "${BREWFILE}" 2>/dev/null)
        else
            last_modified=$(stat -c "%y" "${BREWFILE}" 2>/dev/null | cut -d'.' -f1)
        fi
        echo -e "${CYAN}Last Modified:${NC}"
        echo "  ${last_modified}"
        echo ""
    fi

    # Package counts in Brewfile
    local brew_count cask_count tap_count vscode_count
    brew_count=$(grep -c '^brew ' "${BREWFILE}" 2>/dev/null || echo "0")
    cask_count=$(grep -c '^cask ' "${BREWFILE}" 2>/dev/null || echo "0")
    tap_count=$(grep -c '^tap ' "${BREWFILE}" 2>/dev/null || echo "0")
    vscode_count=$(grep -c '^vscode ' "${BREWFILE}" 2>/dev/null || echo "0")

    echo -e "${CYAN}Brewfile Contents:${NC}"
    echo "  Taps: ${tap_count}"
    echo "  Formulae: ${brew_count}"
    echo "  Casks: ${cask_count}"
    echo "  VS Code Extensions: ${vscode_count}"
    echo ""

    # Installed packages
    local installed_formula installed_cask
    installed_formula=$(brew list --formula 2>/dev/null | wc -l | tr -d ' ')
    installed_cask=$(brew list --cask 2>/dev/null | wc -l | tr -d ' ')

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
    if [[ -d "${BREW_BACKUP_DIR}" ]] && [[ -n "$(ls -A "${BREW_BACKUP_DIR}" 2>/dev/null)" ]]; then
        echo ""
        echo -e "${CYAN}Recent Backups:${NC}"
        # shellcheck disable=SC2012
        ls -t "${BREW_BACKUP_DIR}"/Brewfile.backup.* 2>/dev/null | head -n 3 | while read -r backup; do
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
  $(basename "$0") [command] [options]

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

${BLUE}Options:${NC}
  --dry-run        Show what would be done without making changes
  --debug          Enable debug output

${BLUE}Environment Variables:${NC}
  BREWFILE         Path to Brewfile (default: ./Brewfile)
  DRY_RUN          Set to 'true' for dry-run mode
  DEBUG            Set to 'true' for debug output

${BLUE}Examples:${NC}
  $(basename "$0") check          # Check for missing packages
  $(basename "$0") monthly        # Run monthly maintenance
  $(basename "$0") --dry-run update  # Preview update actions

${BLUE}Files:${NC}
  Brewfile               Main configuration file
  Brewfile.lock          Version snapshot (generated by 'snapshot')
  .brew-backups/         Backup directory (auto-created)
  ~/.machine-setup/logs/ Operation logs

${BLUE}Safety Features:${NC}
  • Automatic backups before destructive operations
  • Confirmation prompts for critical actions
  • Keeps last 10 backups automatically
  • Comprehensive logging of all operations
  • Idempotent operations (safe to re-run)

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

    # Parse options
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --dry-run)
                export DRY_RUN=true
                warning "DRY RUN MODE - No changes will be made"
                shift
                ;;
            --debug)
                export DEBUG=true
                shift
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            *)
                command="$1"
                shift
                ;;
        esac
    done

    # Help doesn't need prerequisites
    if [[ "${command}" == "help" ]]; then
        show_help
        exit 0
    fi

    # Check prerequisites for all other commands
    check_brewfile_prerequisites

    # Execute command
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

# Run main function
main "$@"

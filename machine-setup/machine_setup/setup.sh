#!/usr/bin/env bash
# ============================================================
# Machine Setup Orchestrator
# ============================================================
# Purpose: Coordinate all machine setup scripts with proper
#          dependency management and error handling
# Usage: ./setup.sh [profile] [options]

# Load common library
CURRENT_SCRIPT_NAME="setup-orchestrator"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

# ============================================================
# CONFIGURATION
# ============================================================
readonly BREWFILE_SCRIPT="${SCRIPT_DIR}/brewfile-maintenance.sh"
readonly PACKAGE_SCRIPT="${SCRIPT_DIR}/package.sh"
readonly STARTUP_SCRIPT="${SCRIPT_DIR}/startup.sh"

# ============================================================
# PROFILE DEFINITIONS
# ============================================================

run_minimal_profile() {
    print_section "Minimal Profile: Brewfile Verification"

    info "This profile verifies your Brewfile packages are installed"
    echo ""

    if [[ ! -f "$BREWFILE_SCRIPT" ]]; then
        error "brewfile-maintenance.sh not found at: $BREWFILE_SCRIPT"
        return 1
    fi

    "$BREWFILE_SCRIPT" check
}

run_analytics_profile() {
    print_section "Analytics Profile: M1 Pro Analytics Environment"

    info "This profile sets up a complete analytics environment"
    info "Includes: Python, databases, ML tools, Jupyter, and more"
    echo ""

    if ! confirm "This will install analytics tools and configure your system. Continue?" "y"; then
        warning "Analytics setup cancelled"
        return 1
    fi

    # Step 1: Verify Brewfile
    info "Step 1/2: Verifying Brewfile packages..."
    if [[ -f "$BREWFILE_SCRIPT" ]]; then
        "$BREWFILE_SCRIPT" check || warning "Some Brewfile packages may be missing"
    else
        warning "Brewfile maintenance script not found, skipping verification"
    fi

    echo ""

    # Step 2: Run analytics setup
    info "Step 2/2: Running analytics environment setup..."
    if [[ ! -f "$PACKAGE_SCRIPT" ]]; then
        error "package.sh not found at: $PACKAGE_SCRIPT"
        return 1
    fi

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would execute: $PACKAGE_SCRIPT"
    else
        "$PACKAGE_SCRIPT"
    fi

    echo ""
    success "Analytics profile setup complete!"
    info "Run 'check-env' to verify your analytics environment"
}

run_startup_profile() {
    print_section "Startup Profile: Complete Day 1 Startup Stack"

    info "This profile sets up a complete startup development environment"
    info "Includes: All programming languages, databases, cloud tools, DevOps, and more"
    echo ""

    warning "This is a comprehensive installation that may take 30-60 minutes"
    echo ""

    if ! confirm "This will install the complete startup stack. Continue?" "n"; then
        warning "Startup setup cancelled"
        return 1
    fi

    # Step 1: Verify Brewfile
    info "Step 1/2: Verifying Brewfile packages..."
    if [[ -f "$BREWFILE_SCRIPT" ]]; then
        "$BREWFILE_SCRIPT" check || warning "Some Brewfile packages may be missing"
    else
        warning "Brewfile maintenance script not found, skipping verification"
    fi

    echo ""

    # Step 2: Run startup setup
    info "Step 2/2: Running complete startup environment setup..."
    if [[ ! -f "$STARTUP_SCRIPT" ]]; then
        error "startup.sh not found at: $STARTUP_SCRIPT"
        return 1
    fi

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would execute: $STARTUP_SCRIPT"
    else
        "$STARTUP_SCRIPT"
    fi

    echo ""
    success "Startup profile setup complete!"
    info "Run 'startup-check' to verify your development environment"
}

run_brewfile_only() {
    print_section "Brewfile Maintenance"

    local command="${1:-status}"

    if [[ ! -f "$BREWFILE_SCRIPT" ]]; then
        error "brewfile-maintenance.sh not found at: $BREWFILE_SCRIPT"
        return 1
    fi

    "$BREWFILE_SCRIPT" "$command"
}

# ============================================================
# SYSTEM STATUS
# ============================================================

show_system_status() {
    print_section "Machine Setup Status"

    # System information
    print_system_info
    echo ""

    # Check for setup scripts
    echo -e "${CYAN}Available Setup Scripts:${NC}"
    [[ -f "$BREWFILE_SCRIPT" ]] && echo "  ✓ brewfile-maintenance.sh" || echo "  ✗ brewfile-maintenance.sh"
    [[ -f "$PACKAGE_SCRIPT" ]] && echo "  ✓ package.sh (Analytics)" || echo "  ✗ package.sh"
    [[ -f "$STARTUP_SCRIPT" ]] && echo "  ✓ startup.sh (Startup)" || echo "  ✗ startup.sh"
    echo ""

    # Check for installed tools
    echo -e "${CYAN}Core Tools Status:${NC}"
    check_command "brew" "false" && echo "  ✓ Homebrew" || echo "  ✗ Homebrew"
    check_command "python3" "false" && echo "  ✓ Python" || echo "  ✗ Python"
    check_command "node" "false" && echo "  ✓ Node.js" || echo "  ✗ Node.js"
    check_command "docker" "false" && echo "  ✓ Docker" || echo "  ✗ Docker"
    check_command "git" "false" && echo "  ✓ Git" || echo "  ✗ Git"
    echo ""

    # Check for analytics environment
    if [[ -d ~/.python-envs/analytics ]]; then
        echo -e "${CYAN}Analytics Environment:${NC}"
        echo "  ✓ Python virtual environment exists"
        if [[ -f ~/.local/bin/check-env ]]; then
            echo "  ✓ check-env utility installed"
        fi
        echo ""
    fi

    # Check for startup environment
    if [[ -f ~/.local/bin/startup-check ]]; then
        echo -e "${CYAN}Startup Environment:${NC}"
        echo "  ✓ startup-check utility installed"
        if [[ -f ~/.local/bin/startup-env ]]; then
            echo "  ✓ startup-env utility installed"
        fi
        echo ""
    fi

    # Recent logs
    if [[ -d "$LOG_DIR" ]]; then
        echo -e "${CYAN}Recent Logs:${NC}"
        # shellcheck disable=SC2012
        ls -t "$LOG_DIR"/*.log 2>/dev/null | head -n 3 | while read -r log; do
            echo "  $(basename "$log")"
        done
        echo ""
    fi
}

# ============================================================
# HELP AND USAGE
# ============================================================

show_help() {
    cat << EOF
${CYAN}Machine Setup Orchestrator${NC}

${BLUE}Usage:${NC}
  $(basename "$0") [profile] [options]

${BLUE}Profiles:${NC}
  ${GREEN}minimal${NC}       Verify Brewfile packages only
  ${GREEN}analytics${NC}     Complete analytics environment (Python, ML, Jupyter, databases)
  ${GREEN}startup${NC}       Full Day 1 startup stack (all languages, cloud tools, DevOps)
  ${GREEN}brewfile${NC}      Run Brewfile maintenance operations
  ${GREEN}status${NC}        Show current system status

${BLUE}Brewfile Commands:${NC}
  brewfile [command]  Run brewfile maintenance (check, install, update, etc.)
                      See: ./brewfile-maintenance.sh help

${BLUE}Options:${NC}
  --dry-run          Show what would be done without making changes
  --debug            Enable debug output
  --help, -h         Show this help message

${BLUE}Environment Variables:${NC}
  DRY_RUN            Set to 'true' for dry-run mode
  DEBUG              Set to 'true' for debug output

${BLUE}Examples:${NC}
  # Show system status
  $(basename "$0") status

  # Verify Brewfile packages
  $(basename "$0") minimal

  # Set up analytics environment
  $(basename "$0") analytics

  # Set up complete startup environment
  $(basename "$0") startup

  # Run Brewfile maintenance
  $(basename "$0") brewfile check
  $(basename "$0") brewfile monthly

  # Dry-run mode
  $(basename "$0") --dry-run analytics

${BLUE}Profile Descriptions:${NC}

  ${GREEN}Minimal Profile:${NC}
    • Fastest option (< 1 minute)
    • Only verifies Brewfile packages
    • Good for quick health checks

  ${GREEN}Analytics Profile:${NC}
    • Moderate installation (~15-30 minutes)
    • Python 3.13 with analytics packages
    • PostgreSQL, Redis, DuckDB databases
    • Jupyter Lab environment
    • ML tools (pandas, numpy, scikit-learn)
    • Optimized for M1 Pro with 16GB RAM

  ${GREEN}Startup Profile:${NC}
    • Comprehensive installation (~30-60 minutes)
    • All programming languages (Python, Node, Go, Rust, Java, PHP)
    • All databases (PostgreSQL, MySQL, MongoDB, Redis, etc.)
    • Docker, Kubernetes, cloud tools (AWS, GCP, Azure)
    • Security tools, DevOps tools, monitoring
    • Mobile development (React Native, Flutter)
    • Complete Day 1 startup ready environment

${BLUE}Post-Setup Commands:${NC}

  After Analytics Profile:
    check-env              # Verify analytics environment
    activate-analytics     # Activate Python environment
    start-jupyter         # Launch Jupyter Lab

  After Startup Profile:
    startup-check         # Verify startup environment
    startup-env web       # Switch to web development mode
    new-saas myapp        # Create new SaaS project

${BLUE}Files & Directories:${NC}
  ~/.machine-setup/logs/    Operation logs
  ~/.machine-setup/backups/ Backup files
  ~/.machine-setup/config/  Configuration files

${BLUE}Safety Features:${NC}
  • All operations are idempotent (safe to re-run)
  • Automatic backups before destructive operations
  • Confirmation prompts for critical actions
  • Comprehensive logging
  • Dry-run mode available

${BLUE}Getting Help:${NC}
  For Brewfile maintenance: ./brewfile-maintenance.sh help
  For issues: Check logs in ~/.machine-setup/logs/

EOF
}

# ============================================================
# MAIN
# ============================================================

main() {
    local profile=""
    local -a remaining_args=()

    # Parse options first
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --dry-run)
                export DRY_RUN=true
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
                if [[ -z "$profile" ]]; then
                    profile="$1"
                else
                    remaining_args+=("$1")
                fi
                shift
                ;;
        esac
    done

    # Default to help if no profile specified
    profile="${profile:-help}"

    # Show warning after parsing if dry-run enabled
    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        warning "DRY RUN MODE - No changes will be made"
        echo ""
    fi

    # Check not running as root
    check_not_root || exit 1

    # Execute profile
    case "${profile}" in
        minimal)
            run_minimal_profile
            ;;
        analytics)
            run_analytics_profile
            ;;
        startup)
            run_startup_profile
            ;;
        brewfile)
            run_brewfile_only "${remaining_args[@]}"
            ;;
        status)
            show_system_status
            ;;
        help)
            show_help
            ;;
        *)
            error "Unknown profile: ${profile}"
            echo ""
            info "Available profiles: minimal, analytics, startup, brewfile, status"
            info "Run '$(basename "$0") help' for detailed usage"
            exit 1
            ;;
    esac
}

# Run main
main "$@"

#!/usr/bin/env bash
# ============================================================
# Common Library for Machine Setup Scripts
# ============================================================
# Shared utilities, logging, system detection, and helpers
# Source this file in all machine setup scripts

# Guard against multiple sourcing
[[ -n "${MACHINE_SETUP_COMMON_LOADED:-}" ]] && return 0
readonly MACHINE_SETUP_COMMON_LOADED=1

# ============================================================
# STRICT MODE
# ============================================================
set -euo pipefail
IFS=$'\n\t'

# ============================================================
# COLORS
# ============================================================
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly PURPLE='\033[0;35m'
readonly CYAN='\033[0;36m'
readonly NC='\033[0m' # No Color

# ============================================================
# PATHS & DIRECTORIES
# ============================================================
readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[1]}")" && pwd)"
readonly LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly ROOT_DIR="$(dirname "$LIB_DIR")"
readonly LOG_DIR="${HOME}/.machine-setup/logs"
readonly BACKUP_DIR="${HOME}/.machine-setup/backups"
readonly CONFIG_DIR="${HOME}/.machine-setup/config"

# Create required directories
mkdir -p "$LOG_DIR" "$BACKUP_DIR" "$CONFIG_DIR"

# ============================================================
# LOGGING SETUP
# ============================================================
# Log file for current script (will be set by calling script)
CURRENT_SCRIPT_NAME="${CURRENT_SCRIPT_NAME:-machine-setup}"
readonly LOG_FILE="${LOG_DIR}/${CURRENT_SCRIPT_NAME}_$(date +%Y%m%d_%H%M%S).log"

# Rotate old logs (keep last 10)
rotate_logs() {
    local log_pattern="${LOG_DIR}/${CURRENT_SCRIPT_NAME}_*.log"
    # shellcheck disable=SC2012
    ls -t ${log_pattern} 2>/dev/null | tail -n +11 | xargs rm -f 2>/dev/null || true
}

rotate_logs

# ============================================================
# LOGGING FUNCTIONS
# ============================================================

log() {
    local timestamp
    timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[${timestamp}] $*" | tee -a "${LOG_FILE}"
}

info() {
    echo -e "${BLUE}ℹ${NC} $*" | tee -a >(sed 's/\x1b\[[0-9;]*m//g' >> "${LOG_FILE}")
}

success() {
    echo -e "${GREEN}✓${NC} $*" | tee -a >(sed 's/\x1b\[[0-9;]*m//g' >> "${LOG_FILE}")
}

warning() {
    echo -e "${YELLOW}⚠${NC} $*" | tee -a >(sed 's/\x1b\[[0-9;]*m//g' >> "${LOG_FILE}")
}

error() {
    echo -e "${RED}✗${NC} $*" >&2 | tee -a >(sed 's/\x1b\[[0-9;]*m//g' >> "${LOG_FILE}")
}

debug() {
    if [[ "${DEBUG:-false}" == "true" ]]; then
        echo -e "${PURPLE}[DEBUG]${NC} $*" | tee -a >(sed 's/\x1b\[[0-9;]*m//g' >> "${LOG_FILE}")
    fi
}

# ============================================================
# ERROR HANDLING
# ============================================================

# Error trap handler
error_trap() {
    local line_no=$1
    local bash_lineno=$2
    local exit_code=$3

    error "Script failed at line ${line_no} with exit code ${exit_code}"

    if [[ "${exit_code}" -ne 0 ]]; then
        error "Stack trace:"
        local frame=0
        while caller $frame; do
            ((frame++))
        done | tee -a "${LOG_FILE}"
    fi

    cleanup_on_error
}

# Set error trap
trap 'error_trap ${LINENO} ${BASH_LINENO} $?' ERR

# Cleanup function (can be overridden by calling script)
cleanup_on_error() {
    warning "Performing cleanup after error..."
    # Add any cleanup operations here
    debug "Error cleanup completed"
}

# ============================================================
# USER INTERACTION
# ============================================================

confirm() {
    local prompt="$1"
    local default="${2:-n}"
    local response

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would ask: ${prompt}"
        return 0
    fi

    if [[ "${default}" == "y" ]]; then
        prompt="${prompt} [Y/n] "
    else
        prompt="${prompt} [y/N] "
    fi

    read -r -p "$(echo -e "${CYAN}?${NC} ${prompt}")" response
    response=${response:-${default}}

    [[ "${response}" =~ ^[Yy]$ ]]
}

# ============================================================
# SYSTEM DETECTION
# ============================================================

detect_system() {
    local var_name=$1

    # Get system info
    local arch=$(uname -m)
    local os=$(uname -s)
    local cpu_brand=$(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo "Unknown")
    local cpu_cores=$(sysctl -n hw.ncpu 2>/dev/null || echo "0")
    local memory_gb=$(( $(sysctl -n hw.memsize 2>/dev/null || echo "0") / 1024 / 1024 / 1024 ))
    local macos_version=$(sw_vers -productVersion 2>/dev/null || echo "Unknown")

    # Determine system tier based on cores and memory
    local tier optimal_threads container_cpu container_memory db_memory
    if [[ $cpu_cores -ge 12 && $memory_gb -ge 32 ]]; then
        tier="high-end"
        optimal_threads=8
        container_cpu=8
        container_memory=12
        db_memory="4GB"
    elif [[ $cpu_cores -ge 8 && $memory_gb -ge 16 ]]; then
        tier="mid-range"
        optimal_threads=6
        container_cpu=6
        container_memory=8
        db_memory="2GB"
    else
        tier="entry"
        optimal_threads=4
        container_cpu=4
        container_memory=6
        db_memory="1GB"
    fi

    # Set values in the associative array
    eval "${var_name}[arch]='$arch'"
    eval "${var_name}[os]='$os'"
    eval "${var_name}[cpu_brand]='$cpu_brand'"
    eval "${var_name}[cpu_cores]='$cpu_cores'"
    eval "${var_name}[memory_gb]='$memory_gb'"
    eval "${var_name}[macos_version]='$macos_version'"
    eval "${var_name}[tier]='$tier'"
    eval "${var_name}[optimal_threads]='$optimal_threads'"
    eval "${var_name}[container_cpu]='$container_cpu'"
    eval "${var_name}[container_memory]='$container_memory'"
    eval "${var_name}[db_memory]='$db_memory'"
}

print_system_info() {
    declare -A sys_info
    detect_system sys_info

    info "System Information:"
    echo "  Architecture: ${sys_info[arch]}"
    echo "  OS: ${sys_info[os]} ${sys_info[macos_version]}"
    echo "  CPU: ${sys_info[cpu_brand]}"
    echo "  Cores: ${sys_info[cpu_cores]}"
    echo "  Memory: ${sys_info[memory_gb]}GB"
    echo "  Tier: ${sys_info[tier]}"
}

# ============================================================
# PREREQUISITE CHECKS
# ============================================================

check_command() {
    local cmd="$1"
    local required="${2:-true}"

    if command -v "$cmd" &> /dev/null; then
        debug "✓ Found command: $cmd"
        return 0
    else
        if [[ "$required" == "true" ]]; then
            error "Required command not found: $cmd"
            return 1
        else
            warning "Optional command not found: $cmd"
            return 0
        fi
    fi
}

check_homebrew() {
    if ! command -v brew &> /dev/null; then
        error "Homebrew is not installed. Please install it first."
        echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        return 1
    fi
    debug "✓ Homebrew found at $(which brew)"
    return 0
}

check_xcode_tools() {
    if ! xcode-select -p &> /dev/null; then
        error "Xcode Command Line Tools not installed"
        info "Installing Xcode Command Line Tools..."
        xcode-select --install
        error "Please complete Xcode installation and re-run this script"
        return 1
    fi
    debug "✓ Xcode Command Line Tools found"
    return 0
}

check_prerequisites() {
    info "Checking prerequisites..."

    local all_checks_passed=true

    check_xcode_tools || all_checks_passed=false
    check_homebrew || all_checks_passed=false

    if [[ "$all_checks_passed" == "true" ]]; then
        success "All prerequisites met"
        return 0
    else
        error "Some prerequisites are missing"
        return 1
    fi
}

# ============================================================
# IDEMPOTENT OPERATIONS
# ============================================================

# Idempotent directory creation
ensure_directory() {
    local dir="$1"
    if [[ ! -d "$dir" ]]; then
        mkdir -p "$dir"
        debug "Created directory: $dir"
    else
        debug "Directory already exists: $dir"
    fi
}

# Idempotent brew install
brew_install_package() {
    local package="$1"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would install: $package"
        return 0
    fi

    if brew list "$package" &>/dev/null; then
        debug "✓ Already installed: $package"
        return 0
    else
        info "Installing: $package"
        brew install "$package"
        success "Installed: $package"
        return 0
    fi
}

# Idempotent brew cask install
brew_install_cask() {
    local cask="$1"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would install cask: $cask"
        return 0
    fi

    if brew list --cask "$cask" &>/dev/null; then
        debug "✓ Already installed: $cask"
        return 0
    else
        info "Installing cask: $cask"
        brew install --cask "$cask"
        success "Installed cask: $cask"
        return 0
    fi
}

# Idempotent npm global install
npm_install_global() {
    local package="$1"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would install npm package: $package"
        return 0
    fi

    if npm list -g "$package" &>/dev/null; then
        debug "✓ Already installed: $package"
        return 0
    else
        info "Installing npm package: $package"
        npm install -g "$package"
        success "Installed: $package"
        return 0
    fi
}

# Idempotent pip install
pip_install_package() {
    local package="$1"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would install pip package: $package"
        return 0
    fi

    if pip3 show "$package" &>/dev/null; then
        debug "✓ Already installed: $package"
        return 0
    else
        info "Installing pip package: $package"
        pip3 install "$package"
        success "Installed: $package"
        return 0
    fi
}

# Idempotent service start
brew_start_service() {
    local service="$1"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would start service: $service"
        return 0
    fi

    if brew services list | grep -q "$service.*started"; then
        debug "✓ Service already running: $service"
        return 0
    else
        info "Starting service: $service"
        brew services start "$service"
        success "Started service: $service"
        return 0
    fi
}

# ============================================================
# BACKUP OPERATIONS
# ============================================================

create_backup() {
    local file="$1"
    local backup_name

    if [[ ! -f "$file" ]]; then
        warning "Cannot backup non-existent file: $file"
        return 1
    fi

    backup_name="${BACKUP_DIR}/$(basename "$file").backup.$(date '+%Y%m%d_%H%M%S')"

    info "Creating backup: $(basename "$backup_name")"
    cp "$file" "$backup_name"

    # Keep only last 10 backups of this file
    local file_pattern="${BACKUP_DIR}/$(basename "$file").backup.*"
    # shellcheck disable=SC2012
    ls -t ${file_pattern} 2>/dev/null | tail -n +11 | xargs rm -f 2>/dev/null || true

    success "Backup created: $backup_name"
    echo "$backup_name"
}

# ============================================================
# DRY RUN MODE
# ============================================================

safe_execute() {
    local cmd="$*"

    if [[ "${DRY_RUN:-false}" == "true" ]]; then
        info "[DRY RUN] Would execute: $cmd"
        return 0
    else
        debug "Executing: $cmd"
        eval "$cmd"
    fi
}

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

# Check if running as root
check_not_root() {
    if [[ $EUID -eq 0 ]]; then
        error "This script should not be run as root"
        return 1
    fi
    return 0
}

# Parse version string
version_compare() {
    local version1="$1"
    local operator="$2"
    local version2="$3"

    # Simple version comparison using sort -V
    local result
    result=$(printf '%s\n%s\n' "$version1" "$version2" | sort -V | head -n 1)

    case "$operator" in
        "==") [[ "$version1" == "$version2" ]] ;;
        "!=") [[ "$version1" != "$version2" ]] ;;
        "<")  [[ "$result" == "$version1" && "$version1" != "$version2" ]] ;;
        "<=") [[ "$result" == "$version1" ]] ;;
        ">")  [[ "$result" == "$version2" && "$version1" != "$version2" ]] ;;
        ">=") [[ "$result" == "$version2" ]] ;;
        *) error "Invalid operator: $operator"; return 2 ;;
    esac
}

# Print separator line
print_separator() {
    local char="${1:--}"
    local width="${2:-60}"
    printf '%*s\n' "$width" | tr ' ' "$char"
}

# Print section header
print_section() {
    local title="$1"
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  ${title}${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

# ============================================================
# INITIALIZATION MESSAGE
# ============================================================

debug "Common library loaded: ${BASH_SOURCE[0]}"
debug "Log file: ${LOG_FILE}"

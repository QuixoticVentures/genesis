# ============================================================
# Machine Setup - Makefile
# ============================================================
# Convenient make targets for common operations
#
# Quick Start:
#   make setup-genesis     - Complete Day 1 startup environment
#   make setup-analytics   - M1 Pro analytics environment
#   make doctor           - Run system health check
#   make help             - Show all available commands
# ============================================================

.PHONY: help install uninstall setup-genesis setup-analytics setup-minimal \
        list-profiles info-genesis info-analytics doctor validate clean \
        test lint format dev-install update

# Default target
.DEFAULT_GOAL := help

# Colors for output
CYAN := \033[0;36m
GREEN := \033[0;32m
YELLOW := \033[1;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

# ============================================================
# HELP
# ============================================================

help: ## Show this help message
	@echo "$(CYAN)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(CYAN)║$(NC)  $(BLUE)Machine Setup - Makefile Commands$(NC)                       $(CYAN)║$(NC)"
	@echo "$(CYAN)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(BLUE)Quick Start:$(NC)"
	@echo "  $(GREEN)make setup-genesis$(NC)      Complete Day 1 startup environment"
	@echo "  $(GREEN)make setup-analytics$(NC)    M1 Pro analytics environment"
	@echo "  $(GREEN)make doctor$(NC)            System health check"
	@echo ""
	@echo "$(BLUE)Installation:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / { if ($$0 ~ /Installation:/) p=1; else if ($$0 ~ /Setup Profiles:/ || $$0 ~ /Information:/ || $$0 ~ /Development:/ || $$0 ~ /Maintenance:/) p=0; if (p && $$2 != "") printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(BLUE)Setup Profiles:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / { if ($$0 ~ /Setup Profiles:/) p=1; else if ($$0 ~ /Information:/ || $$0 ~ /Development:/ || $$0 ~ /Maintenance:/) p=0; if (p && $$2 != "") printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(BLUE)Information & Diagnostics:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / { if ($$0 ~ /Information:/) p=1; else if ($$0 ~ /Development:/ || $$0 ~ /Maintenance:/) p=0; if (p && $$2 != "") printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(BLUE)Development:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / { if ($$0 ~ /Development:/) p=1; else if ($$0 ~ /Maintenance:/) p=0; if (p && $$2 != "") printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(BLUE)Maintenance:$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / { if ($$0 ~ /Maintenance:/) p=1; if (p && $$2 != "") printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""
	@echo "$(BLUE)Examples:$(NC)"
	@echo "  make setup-genesis              # Full startup stack"
	@echo "  make setup-analytics            # Analytics environment"
	@echo "  make doctor                     # Health check"
	@echo "  make info-genesis              # Profile details"
	@echo ""

# ============================================================
# INSTALLATION
# ============================================================

## Installation:

install: ## Install machine-setup package
	@echo "$(CYAN)▶ Installing machine-setup package...$(NC)"
	@pip3 install --break-system-packages -e .
	@echo "$(GREEN)✅ Installation complete$(NC)"
	@echo "$(BLUE)ℹ️  Run 'make help' to see available commands$(NC)"

uninstall: ## Uninstall machine-setup package
	@echo "$(YELLOW)▶ Uninstalling machine-setup package...$(NC)"
	@pip3 uninstall -y machine-setup || true
	@echo "$(GREEN)✅ Uninstallation complete$(NC)"

reinstall: uninstall install ## Reinstall machine-setup package

# ============================================================
# SETUP PROFILES
# ============================================================

## Setup Profiles:

setup-genesis: install ## Setup Genesis Startup environment (200+ tools, 8 disciplines)
	@echo "$(CYAN)▶ Running Genesis Startup setup...$(NC)"
	@echo "$(BLUE)This will install 200+ tools for full-stack startup development$(NC)"
	@echo "$(YELLOW)Estimated time: 18-25 minutes$(NC)"
	@echo ""
	@machine-setup setup --profile genesis-startup

setup-analytics: install ## Setup M1 Analytics environment (optimized for M1 Pro)
	@echo "$(CYAN)▶ Running M1 Analytics setup...$(NC)"
	@echo "$(BLUE)This will install analytics tools optimized for M1 Pro$(NC)"
	@echo "$(YELLOW)Estimated time: 22-30 minutes$(NC)"
	@echo ""
	@machine-setup setup --profile m1-analytics

setup-minimal: install ## Setup minimal environment (Brewfile verification only)
	@echo "$(CYAN)▶ Running minimal setup...$(NC)"
	@echo "$(BLUE)This will verify Brewfile packages$(NC)"
	@echo "$(YELLOW)Estimated time: < 1 minute$(NC)"
	@echo ""
	@machine-setup setup --profile minimal

setup-default: install ## Setup default environment (essential tools)
	@echo "$(CYAN)▶ Running default setup...$(NC)"
	@machine-setup setup --profile default

# Dry-run targets
dry-run-genesis: install ## Dry-run Genesis setup (show what would be installed)
	@echo "$(CYAN)▶ Dry-run: Genesis Startup setup$(NC)"
	@machine-setup setup --profile genesis-startup --dry-run

dry-run-analytics: install ## Dry-run M1 Analytics setup
	@echo "$(CYAN)▶ Dry-run: M1 Analytics setup$(NC)"
	@machine-setup setup --profile m1-analytics --dry-run

# ============================================================
# INFORMATION & DIAGNOSTICS
# ============================================================

## Information:

list-profiles: install ## List all available profiles
	@echo "$(CYAN)▶ Available Profiles:$(NC)"
	@echo ""
	@machine-setup list-profiles

info-genesis: install ## Show detailed Genesis Startup profile information
	@machine-setup info genesis-startup

info-analytics: install ## Show detailed M1 Analytics profile information
	@machine-setup info m1-analytics

system-info: install ## Display comprehensive system information
	@echo "$(CYAN)▶ System Information:$(NC)"
	@echo ""
	@machine-setup system-info

doctor: install ## Run comprehensive system diagnostics
	@echo "$(CYAN)▶ Running system health check...$(NC)"
	@echo ""
	@machine-setup doctor

doctor-genesis: install ## Run diagnostics for Genesis Startup profile
	@echo "$(CYAN)▶ Running health check for Genesis Startup...$(NC)"
	@echo ""
	@machine-setup doctor --profile genesis-startup

doctor-analytics: install ## Run diagnostics for M1 Analytics profile
	@echo "$(CYAN)▶ Running health check for M1 Analytics...$(NC)"
	@echo ""
	@machine-setup doctor --profile m1-analytics

validate-genesis: install ## Validate Genesis Startup profile configuration
	@machine-setup validate genesis-startup

validate-analytics: install ## Validate M1 Analytics profile configuration
	@machine-setup validate m1-analytics

# ============================================================
# MIGRATION
# ============================================================

migrate-startup: install ## Migrate from legacy startup.sh script
	@echo "$(CYAN)▶ Migrating from startup.sh...$(NC)"
	@machine-setup migrate --from-script machine_setup/startup.sh --to-profile custom-startup

migrate-package: install ## Migrate from legacy package.sh script
	@echo "$(CYAN)▶ Migrating from package.sh...$(NC)"
	@machine-setup migrate --from-script machine_setup/package.sh --to-profile custom-analytics

analyze-startup: install ## Analyze legacy startup.sh (no migration)
	@echo "$(CYAN)▶ Analyzing startup.sh...$(NC)"
	@machine-setup migrate --from-script machine_setup/startup.sh --analyze-only

analyze-package: install ## Analyze legacy package.sh (no migration)
	@echo "$(CYAN)▶ Analyzing package.sh...$(NC)"
	@machine-setup migrate --from-script machine_setup/package.sh --analyze-only

# ============================================================
# DEVELOPMENT
# ============================================================

## Development:

dev-install: ## Install package with development dependencies
	@echo "$(CYAN)▶ Installing with development dependencies...$(NC)"
	@pip3 install --break-system-packages -e ".[dev]"
	@echo "$(GREEN)✅ Development installation complete$(NC)"

test: ## Run test suite
	@echo "$(CYAN)▶ Running tests...$(NC)"
	@pytest tests/ -v

test-unit: ## Run unit tests only
	@echo "$(CYAN)▶ Running unit tests...$(NC)"
	@pytest tests/unit/ -v

test-integration: ## Run integration tests
	@echo "$(CYAN)▶ Running integration tests...$(NC)"
	@pytest tests/integration/ -v

test-coverage: ## Run tests with coverage report
	@echo "$(CYAN)▶ Running tests with coverage...$(NC)"
	@pytest tests/ --cov=machine_setup --cov-report=html --cov-report=term
	@echo "$(GREEN)✅ Coverage report generated in htmlcov/$(NC)"

lint: ## Run linting checks
	@echo "$(CYAN)▶ Running linting...$(NC)"
	@flake8 machine_setup/
	@echo "$(GREEN)✅ Linting passed$(NC)"

format: ## Format code with black
	@echo "$(CYAN)▶ Formatting code...$(NC)"
	@black machine_setup/
	@echo "$(GREEN)✅ Code formatted$(NC)"

type-check: ## Run type checking with mypy
	@echo "$(CYAN)▶ Running type checking...$(NC)"
	@mypy machine_setup/
	@echo "$(GREEN)✅ Type checking passed$(NC)"

check-all: lint type-check test ## Run all checks (lint, type-check, test)

# ============================================================
# MAINTENANCE
# ============================================================

## Maintenance:

clean: ## Clean build artifacts and cache files
	@echo "$(CYAN)▶ Cleaning build artifacts...$(NC)"
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name ".coverage" -delete 2>/dev/null || true
	@echo "$(GREEN)✅ Cleanup complete$(NC)"

clean-all: clean uninstall ## Complete cleanup (remove all artifacts and uninstall)
	@echo "$(GREEN)✅ Complete cleanup finished$(NC)"

update: ## Update package and dependencies
	@echo "$(CYAN)▶ Updating package...$(NC)"
	@pip3 install --upgrade pip
	@pip3 install --break-system-packages -e . --upgrade
	@echo "$(GREEN)✅ Update complete$(NC)"

update-all: ## Update all installed modules (Homebrew, Python, Node.js, Rust, Go)
	@echo "$(CYAN)▶ Updating all modules...$(NC)"
	@./scripts/update-all-modules.sh

update-all-dry-run: ## Preview updates without making changes
	@echo "$(CYAN)▶ Dry-run: Update all modules$(NC)"
	@./scripts/update-all-modules.sh --dry-run

update-homebrew: ## Update only Homebrew packages (base, infrastructure, security, productivity)
	@echo "$(CYAN)▶ Updating Homebrew packages...$(NC)"
	@./scripts/update-all-modules.sh --skip-python --skip-nodejs --skip-rust --skip-go

update-languages: ## Update only development language packages (Python, Node.js, Rust, Go)
	@echo "$(CYAN)▶ Updating language packages...$(NC)"
	@./scripts/update-all-modules.sh --skip-homebrew

update-nodejs: ## Update Node.js to latest LTS (idempotent, safe to re-run)
	@echo "$(CYAN)▶ Updating Node.js...$(NC)"
	@./scripts/update-nodejs.sh

update-nodejs-dry-run: ## Preview Node.js update without making changes
	@echo "$(CYAN)▶ Dry-run: Node.js update$(NC)"
	@./scripts/update-nodejs.sh --dry-run

update-nodejs-22: ## Update Node.js to version 22 (latest)
	@echo "$(CYAN)▶ Updating Node.js to v22...$(NC)"
	@./scripts/update-nodejs.sh --target 22

brewfile-maintenance: ## Run Brewfile maintenance (update, check, cleanup)
	@echo "$(CYAN)▶ Running Brewfile maintenance...$(NC)"
	@./machine_setup/brewfile-maintenance.sh monthly

brewfile-status: ## Show Brewfile status
	@echo "$(CYAN)▶ Brewfile Status:$(NC)"
	@./machine_setup/brewfile-maintenance.sh status

requirements-update: ## Update requirements files
	@echo "$(CYAN)▶ Updating requirements...$(NC)"
	@pip-compile requirements/base.in -o requirements/base.txt
	@pip-compile requirements/dev.in -o requirements/dev.txt
	@echo "$(GREEN)✅ Requirements updated$(NC)"

# ============================================================
# QUICK ALIASES
# ============================================================

# Short aliases for common commands
s: setup-genesis ## Alias for setup-genesis
a: setup-analytics ## Alias for setup-analytics
d: doctor ## Alias for doctor
i: info-genesis ## Alias for info-genesis
l: list-profiles ## Alias for list-profiles
t: test ## Alias for test

# ============================================================
# SHELL INTEGRATION
# ============================================================

shell-setup: ## Setup shell integration (add to .zshrc/.bashrc)
	@echo "$(CYAN)▶ Shell Integration Commands:$(NC)"
	@echo ""
	@echo "Add these to your ~/.zshrc or ~/.bashrc:"
	@echo ""
	@echo "# Machine Setup aliases"
	@echo "alias ms='make -C $(CURDIR)'"
	@echo "alias ms-genesis='make -C $(CURDIR) setup-genesis'"
	@echo "alias ms-analytics='make -C $(CURDIR) setup-analytics'"
	@echo "alias ms-doctor='make -C $(CURDIR) doctor'"
	@echo ""
	@echo "Then run: source ~/.zshrc  # or source ~/.bashrc"

# ============================================================
# VERSION INFO
# ============================================================

version: ## Show package version
	@machine-setup --version 2>/dev/null || echo "Not installed. Run 'make install' first."

# ============================================================
# BOOTSTRAP
# ============================================================

bootstrap: ## Bootstrap complete setup (install + genesis)
	@echo "$(CYAN)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(CYAN)║$(NC)  $(BLUE)Machine Setup - Complete Bootstrap$(NC)                      $(CYAN)║$(NC)"
	@echo "$(CYAN)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(YELLOW)This will:$(NC)"
	@echo "  1. Install machine-setup package"
	@echo "  2. Run Genesis Startup setup (200+ tools)"
	@echo "  3. Configure your development environment"
	@echo ""
	@echo "$(YELLOW)Estimated time: 20-30 minutes$(NC)"
	@echo ""
	@read -p "Continue? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		$(MAKE) setup-genesis; \
	else \
		echo "$(YELLOW)Bootstrap cancelled$(NC)"; \
	fi

# ============================================================
# STATUS CHECK
# ============================================================

status: ## Show current installation status
	@echo "$(CYAN)▶ Machine Setup Status:$(NC)"
	@echo ""
	@if command -v machine-setup &> /dev/null; then \
		echo "$(GREEN)✅ Package installed$(NC)"; \
		machine-setup --version; \
	else \
		echo "$(YELLOW)⚠️  Package not installed$(NC)"; \
		echo "$(BLUE)Run 'make install' to install$(NC)"; \
	fi
	@echo ""
	@echo "$(CYAN)System Information:$(NC)"
	@echo "  Python: $$(python3 --version 2>&1)"
	@echo "  Pip: $$(pip3 --version 2>&1 | head -1)"
	@echo "  Platform: $$(uname -s)"
	@echo "  Architecture: $$(uname -m)"

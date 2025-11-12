# Project-Level npm Management Guide

## Table of Contents
1. [Overview](#overview)
2. [Dependency Management Philosophy](#dependency-management-philosophy)
3. [Migrating Existing Projects](#migrating-existing-projects)
4. [Project-Specific Best Practices](#project-specific-best-practices)
5. [Workspace Management Strategies](#workspace-management-strategies)
6. [Dependency Update Strategy](#dependency-update-strategy)
7. [Security and Quality Checks](#security-and-quality-checks)
8. [Team Collaboration Patterns](#team-collaboration-patterns)
9. [Automation Scripts](#automation-scripts)
10. [Migration Checklist](#migration-checklist)

## Overview

This guide establishes best practices for managing npm dependencies on a project-by-project basis within the context of your global Node.js development setup. The focus is on creating reproducible, secure, and maintainable project environments while leveraging your global tooling for consistency.

**Core Principles:**
- **Local Dependencies**: All project-specific packages installed locally
- **Global Tools**: Only development utilities installed globally
- **Consistency**: Standardized patterns across all projects
- **Reproducibility**: Lock files and version constraints ensure consistent builds
- **Security**: Regular audits and automated vulnerability checks

## Dependency Management Philosophy

### Local Dependencies (Project-Specific)

**All runtime and development dependencies should be local to each project:**

```json
{
  "name": "my-project",
  "dependencies": {
    "express": "^4.18.2",
    "mongoose": "^7.4.0",
    "jsonwebtoken": "^9.0.1",
    "cors": "^2.8.5",
    "helmet": "^7.0.0"
  },
  "devDependencies": {
    "@types/node": "^20.4.5",
    "@types/express": "^4.17.17",
    "typescript": "^5.1.6",
    "jest": "^29.6.2",
    "nodemon": "^3.0.1",
    "eslint": "^8.46.0",
    "prettier": "^3.0.0",
    "husky": "^8.0.3",
    "lint-staged": "^13.2.3"
  }
}
```

### Global Tools (Development Utilities Only)

**Keep these tools global - they're cross-project utilities:**

```bash
# Project creation and scaffolding
create-react-app
@nestjs/cli

# Development servers and utilities
serve
http-server
pm2

# Package management utilities
npm-check-updates
npm-name-cli

# Documentation and utility tools
tldr
tree-cli
```

**Verify your global tools:**
```bash
pnpm list -g --depth=0 | grep -E "(create-|serve|pm2|npm-check)"
```

### Why This Separation Matters

**Benefits of Local Dependencies:**
- **Reproducible Builds**: Same versions across all environments
- **No Version Conflicts**: Each project uses its own dependency versions
- **Team Consistency**: All team members use identical tool versions
- **CI/CD Reliability**: Build environments match development exactly

**Benefits of Global Tools:**
- **Efficiency**: One installation serves all projects
- **Convenience**: Available from any directory
- **Performance**: Faster project initialization

## Migrating Existing Projects

### Step 1: Project Audit Script

Create an audit script to assess your existing projects:

**Create `~/bin/audit-project`:**

```bash
#!/bin/bash

PROJECT_DIR=${1:-.}
cd "$PROJECT_DIR"

echo "🔍 Auditing project: $(basename $(pwd))"
echo "=================================="

# Check for package.json
if [ ! -f "package.json" ]; then
    echo "❌ No package.json found"
    echo "💡 Run 'pnpm init' to create one"
    exit 1
fi

# Node version check
if [ -f ".nvmrc" ]; then
    NVMRC_VERSION=$(cat .nvmrc)
    CURRENT_VERSION=$(node --version)
    echo "✅ .nvmrc found: $NVMRC_VERSION"
    echo "📍 Current Node: $CURRENT_VERSION"
    if [ "$NVMRC_VERSION" != "$CURRENT_VERSION" ]; then
        echo "⚠️  Version mismatch - run 'nvm use'"
    fi
else
    echo "⚠️  No .nvmrc file - consider adding one"
    echo "  Current Node version: $(node --version)"
    echo "  Add with: echo '$(node --version)' > .nvmrc"
fi

# Package manager detection
if [ -f "pnpm-lock.yaml" ]; then
    echo "✅ Using pnpm"
elif [ -f "yarn.lock" ]; then
    echo "⚠️  Using yarn - consider migrating to pnpm"
    echo "  Migration: rm yarn.lock && pnpm import && pnpm install"
elif [ -f "package-lock.json" ]; then
    echo "⚠️  Using npm - consider migrating to pnpm"
    echo "  Migration: rm package-lock.json && pnpm import && pnpm install"
else
    echo "❓ No lock file found"
fi

# Dependency analysis
echo ""
echo "📦 Key Dependencies:"
if command -v jq > /dev/null; then
    echo "Runtime deps:" $(jq -r '.dependencies | keys[]' package.json 2>/dev/null | wc -l)
    echo "Dev deps:" $(jq -r '.devDependencies | keys[]' package.json 2>/dev/null | wc -l)
else
    npm ls --depth=0 2>/dev/null | grep -E "(typescript|eslint|prettier|jest)" || echo "No common dev tools found locally"
fi

# Scripts analysis
echo ""
echo "📋 Available Scripts:"
npm run 2>&1 | grep -E "(dev|build|test|lint|start)" || echo "No standard scripts found"

# Security audit
echo ""
echo "🔒 Security Status:"
if command -v pnpm > /dev/null; then
    pnpm audit --summary 2>/dev/null || echo "No vulnerabilities found"
else
    npm audit --audit-level=moderate 2>/dev/null || echo "Cannot run audit"
fi

# Configuration files check
echo ""
echo "⚙️  Configuration Files:"
for file in .eslintrc.js .eslintrc.json .prettierrc tsconfig.json jest.config.js; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ $file missing"
    fi
done

echo ""
echo "💡 Next Steps:"
echo "  1. Run 'standardize-project' to apply consistent configuration"
echo "  2. Run 'migrate-to-pnpm' if not using pnpm"
echo "  3. Ensure all dev tools are local dependencies"
echo "  4. Set up git hooks with husky"
```

### Step 2: Package Manager Migration

**Create `~/bin/migrate-to-pnpm`:**

```bash
#!/bin/bash

PROJECT_DIR=${1:-.}
cd "$PROJECT_DIR"

echo "🔄 Migrating to pnpm..."

# Backup existing lock files
if [ -f "package-lock.json" ]; then
    echo "📦 Backing up package-lock.json"
    mv package-lock.json package-lock.json.backup
fi

if [ -f "yarn.lock" ]; then
    echo "🧶 Backing up yarn.lock"
    mv yarn.lock yarn.lock.backup
fi

# Clean node_modules
if [ -d "node_modules" ]; then
    echo "🧹 Cleaning node_modules"
    rm -rf node_modules
fi

# Install with pnpm
echo "📥 Installing dependencies with pnpm..."
pnpm install

# Verify installation
if [ $? -eq 0 ]; then
    echo "✅ Migration successful!"
    echo "🗑️  You can now delete backup files:"
    echo "  rm *.backup"
else
    echo "❌ Migration failed - restoring backups"
    [ -f "package-lock.json.backup" ] && mv package-lock.json.backup package-lock.json
    [ -f "yarn.lock.backup" ] && mv yarn.lock.backup yarn.lock
fi
```

### Step 3: Project Standardization

**Create `~/bin/standardize-project`:**

```bash
#!/bin/bash

PROJECT_DIR=${1:-.}
cd "$PROJECT_DIR"

echo "🔧 Standardizing project structure..."

# Add .nvmrc if missing
if [ ! -f ".nvmrc" ]; then
    node --version > .nvmrc
    echo "✅ Added .nvmrc with $(cat .nvmrc)"
fi

# Template directory
TEMPLATE_DIR="$HOME/Development/personal/templates/node-api"

# Configuration files to copy
CONFIG_FILES=".eslintrc.js .prettierrc .gitignore commitlint.config.js"

for file in $CONFIG_FILES; do
    if [ ! -f "$file" ] && [ -f "$TEMPLATE_DIR/$file" ]; then
        cp "$TEMPLATE_DIR/$file" .
        echo "✅ Added $file"
    elif [ -f "$file" ]; then
        echo "ℹ️  $file already exists"
    else
        echo "⚠️  Template $file not found"
    fi
done

# Check and suggest essential dev dependencies
echo ""
echo "📋 Checking essential dev dependencies..."

REQUIRED_DEV_DEPS="typescript @types/node eslint prettier husky lint-staged"
MISSING_DEPS=""

for dep in $REQUIRED_DEV_DEPS; do
    if ! pnpm list "$dep" &>/dev/null; then
        MISSING_DEPS="$MISSING_DEPS $dep"
    fi
done

if [ -n "$MISSING_DEPS" ]; then
    echo "⚠️  Missing dev dependencies:$MISSING_DEPS"
    echo "📥 Install with: pnpm add -D$MISSING_DEPS"
else
    echo "✅ All essential dev dependencies present"
fi

# Check package.json scripts
echo ""
echo "📋 Checking package.json scripts..."

REQUIRED_SCRIPTS="dev build test lint start"
for script in $REQUIRED_SCRIPTS; do
    if grep -q "\"$script\":" package.json; then
        echo "✅ $script script found"
    else
        echo "⚠️  $script script missing"
    fi
done

# Suggest adding engine constraints
if ! grep -q "\"engines\":" package.json; then
    echo ""
    echo "💡 Consider adding engine constraints to package.json:"
    echo '  "engines": {'
    echo '    "node": ">=18.0.0",'
    echo '    "pnpm": ">=8.0.0"'
    echo '  }'
fi

echo ""
echo "✅ Standardization complete!"
```

## Project-Specific Best Practices

### 1. Lock File Management

**Always commit lock files:**
```bash
# Add lock file to git
git add pnpm-lock.yaml
git commit -m "chore: update dependencies"

# For CI/CD environments
pnpm install --frozen-lockfile
```

**Lock file best practices:**
- **Never edit lock files manually**
- **Commit lock files to version control**
- **Use `--frozen-lockfile` in CI/CD**
- **Regularly update dependencies with `pnpm update`**

### 2. Version Consistency and Engine Constraints

**Add to every project's package.json:**
```json
{
  "engines": {
    "node": ">=18.0.0",
    "pnpm": ">=8.0.0"
  },
  "packageManager": "pnpm@8.6.12",
  "volta": {
    "node": "18.17.0",
    "pnpm": "8.6.12"
  }
}
```

### 3. Standardized Scripts

**Essential scripts for every project:**
```json
{
  "scripts": {
    "dev": "NODE_ENV=development nodemon src/app.ts",
    "build": "tsc",
    "start": "NODE_ENV=production node dist/app.js",
    "test": "NODE_ENV=test jest",
    "test:watch": "NODE_ENV=test jest --watch",
    "test:coverage": "NODE_ENV=test jest --coverage",
    "lint": "eslint src/**/*.ts",
    "lint:fix": "eslint src/**/*.ts --fix",
    "format": "prettier --write src/**/*.ts",
    "type-check": "tsc --noEmit",
    "clean": "rm -rf dist",
    "prebuild": "pnpm run clean && pnpm run type-check",
    "postinstall": "husky install",
    "audit": "pnpm audit",
    "audit:fix": "pnpm audit --fix",
    "outdated": "pnpm outdated",
    "update": "pnpm update"
  }
}
```

### 4. Environment-Specific Configuration

**Development environment setup:**
```json
{
  "scripts": {
    "dev": "NODE_ENV=development nodemon --exec 'node --inspect=0.0.0.0:9229 -r ts-node/register' src/app.ts",
    "dev:debug": "NODE_ENV=development nodemon --exec 'node --inspect-brk=0.0.0.0:9229 -r ts-node/register' src/app.ts"
  }
}
```

**Production optimizations:**
```json
{
  "scripts": {
    "start": "NODE_ENV=production node --max-old-space-size=1024 dist/app.js",
    "start:cluster": "NODE_ENV=production pm2 start ecosystem.config.js"
  }
}
```

## Workspace Management Strategies

### Strategy 1: Independent Projects (Recommended)

**Best for:** Unrelated projects, different technology stacks, separate deployment cycles

```
~/Development/personal/projects/
├── e-commerce-api/
│   ├── package.json
│   ├── pnpm-lock.yaml
│   └── src/
├── portfolio-website/
│   ├── package.json
│   ├── pnpm-lock.yaml
│   └── src/
└── mobile-app-backend/
    ├── package.json
    ├── pnpm-lock.yaml
    └── src/
```

**Benefits:**
- Complete independence between projects
- Different Node versions per project
- Separate dependency management
- Individual deployment pipelines

### Strategy 2: Monorepo with pnpm Workspaces

**Best for:** Related projects, shared code, coordinated releases

**Project structure:**
```
~/Development/personal/projects/my-platform/
├── pnpm-workspace.yaml
├── package.json
├── apps/
│   ├── api/
│   │   ├── package.json
│   │   └── src/
│   ├── web/
│   │   ├── package.json
│   │   └── src/
│   └── mobile/
│       ├── package.json
│       └── src/
├── packages/
│   ├── shared-types/
│   │   ├── package.json
│   │   └── src/
│   ├── ui-components/
│   │   ├── package.json
│   │   └── src/
│   └── utils/
│       ├── package.json
│       └── src/
└── tools/
    ├── eslint-config/
    └── typescript-config/
```

**pnpm-workspace.yaml:**
```yaml
packages:
  - 'apps/*'
  - 'packages/*'
  - 'tools/*'
```

**Root package.json:**
```json
{
  "name": "my-platform",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "pnpm --recursive --parallel run dev",
    "build": "pnpm --recursive run build",
    "test": "pnpm --recursive run test",
    "lint": "pnpm --recursive run lint",
    "clean": "pnpm --recursive run clean",
    "typecheck": "pnpm --recursive run type-check",
    "changeset": "changeset",
    "version-packages": "changeset version",
    "release": "pnpm build && changeset publish"
  },
  "devDependencies": {
    "@changesets/cli": "^2.26.2",
    "typescript": "^5.1.6",
    "eslint": "^8.46.0",
    "prettier": "^3.0.0",
    "turbo": "^1.10.12"
  }
}
```

**Individual package.json (apps/api/package.json):**
```json
{
  "name": "@my-platform/api",
  "version": "1.0.0",
  "private": true,
  "dependencies": {
    "@my-platform/shared-types": "workspace:*",
    "@my-platform/utils": "workspace:*",
    "express": "^4.18.2"
  },
  "devDependencies": {
    "@my-platform/eslint-config": "workspace:*",
    "@my-platform/typescript-config": "workspace:*"
  }
}
```

### Strategy 3: Hybrid Approach

**Combine both strategies based on project relationships:**

```
~/Development/personal/projects/
├── independent-projects/
│   ├── blog-cms/
│   ├── client-website/
│   └── learning-experiments/
└── platform-monorepo/
    ├── pnpm-workspace.yaml
    ├── apps/
    └── packages/
```

## Dependency Update Strategy

### Automated Update Workflow

**Create `~/bin/update-project`:**

```bash
#!/bin/bash

PROJECT_DIR=${1:-.}
cd "$PROJECT_DIR"

echo "🔄 Updating project dependencies in $(basename $(pwd))..."

# Pre-update health check
echo "🏥 Running pre-update health check..."
pnpm test 2>/dev/null || echo "⚠️  Tests failing before update"

# Check for outdated packages
echo ""
echo "📊 Checking for outdated packages:"
pnpm outdated

# Security audit before update
echo ""
echo "🔒 Security audit before update:"
pnpm audit --audit-level=moderate

# Interactive update options
echo ""
echo "Update options:"
echo "1) Update all dependencies (automated)"
echo "2) Update interactively"
echo "3) Update only patch versions"
echo "4) Security updates only"
echo "5) Check only (no updates)"

read -p "Choose option (1-5): " choice

case $choice in
    1)
        echo "🚀 Updating all dependencies..."
        pnpm update
        ;;
    2)
        echo "🎯 Interactive update..."
        pnpm update --interactive
        ;;
    3)
        echo "🔧 Patch updates only..."
        pnpm update --patch
        ;;
    4)
        echo "🛡️  Security updates only..."
        pnpm audit --fix
        ;;
    5)
        echo "👀 Check only - no updates performed"
        exit 0
        ;;
    *)
        echo "❌ Invalid option"
        exit 1
        ;;
esac

# Post-update verification
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Dependencies updated successfully"
    
    # Run tests to verify updates
    echo "🧪 Running tests to verify updates..."
    if pnpm test; then
        echo "✅ Tests passed - updates verified"
        
        # Commit changes
        echo "💾 Committing dependency updates..."
        git add package.json pnpm-lock.yaml
        git commit -m "chore: update dependencies"
        
    else
        echo "❌ Tests failed after update"
        echo "🔄 Consider rolling back with: git checkout package.json pnpm-lock.yaml && pnpm install"
    fi
else
    echo "❌ Update failed"
fi

# Final security audit
echo ""
echo "🔒 Final security audit:"
pnpm audit --audit-level=moderate
```

### Scheduled Update Strategy

**Weekly maintenance script (`~/bin/weekly-maintenance`):**

```bash
#!/bin/bash

echo "📅 Weekly Development Environment Maintenance"
echo "============================================="

# Update global tools
echo "🌐 Updating global tools..."
pnpm update -g

# Find and update all projects
PROJECTS_DIR="$HOME/Development/personal/projects"

if [ -d "$PROJECTS_DIR" ]; then
    echo ""
    echo "🔍 Finding projects to update..."
    
    find "$PROJECTS_DIR" -name "package.json" -not -path "*/node_modules/*" | while read -r pkg; do
        PROJECT_DIR=$(dirname "$pkg")
        PROJECT_NAME=$(basename "$PROJECT_DIR")
        
        echo ""
        echo "📦 Checking $PROJECT_NAME..."
        
        cd "$PROJECT_DIR"
        
        # Check for outdated packages
        OUTDATED=$(pnpm outdated --depth=0 2>/dev/null | wc -l)
        
        if [ "$OUTDATED" -gt 0 ]; then
            echo "⚠️  $PROJECT_NAME has outdated dependencies"
            echo "   Run: update-project $PROJECT_DIR"
        else
            echo "✅ $PROJECT_NAME is up to date"
        fi
        
        # Security audit
        if pnpm audit --audit-level=high >/dev/null 2>&1; then
            echo "🔒 Security: OK"
        else
            echo "🚨 Security vulnerabilities found in $PROJECT_NAME"
            echo "   Run: cd $PROJECT_DIR && pnpm audit --fix"
        fi
    done
fi

echo ""
echo "✅ Weekly maintenance complete!"
```

## Security and Quality Checks

### Project Health Check Script

**Create `~/bin/check-project-health`:**

```bash
#!/bin/bash

PROJECT_DIR=${1:-.}
cd "$PROJECT_DIR"

echo "🏥 Project Health Check: $(basename $(pwd))"
echo "======================================="

# Basic project info
echo "📋 Project Information:"
echo "  Name: $(jq -r '.name // "Unknown"' package.json 2>/dev/null)"
echo "  Version: $(jq -r '.version // "Unknown"' package.json 2>/dev/null)"
echo "  Node version: $(cat .nvmrc 2>/dev/null || echo 'Not specified')"

# Dependency health
echo ""
echo "📦 Dependency Health:"

# Count dependencies
DEP_COUNT=$(jq -r '.dependencies | length' package.json 2>/dev/null || echo 0)
DEV_DEP_COUNT=$(jq -r '.devDependencies | length' package.json 2>/dev/null || echo 0)
echo "  Dependencies: $DEP_COUNT runtime, $DEV_DEP_COUNT development"

# Security vulnerabilities
echo ""
echo "🔒 Security Status:"
if pnpm audit --audit-level=high --json 2>/dev/null | jq -r '.vulnerabilities' | grep -q "high\|critical"; then
    echo "🚨 High/Critical vulnerabilities found!"
    pnpm audit --audit-level=high
    echo "   Fix with: pnpm audit --fix"
else
    echo "✅ No high/critical vulnerabilities"
fi

# Outdated dependencies
echo ""
echo "📅 Dependency Freshness:"
OUTDATED_COUNT=$(pnpm outdated --depth=0 2>/dev/null | grep -v "Package" | wc -l)
if [ "$OUTDATED_COUNT" -gt 0 ]; then
    echo "⚠️  $OUTDATED_COUNT packages are outdated"
    echo "   Update with: update-project"
else
    echo "✅ All dependencies are current"
fi

# Code quality
echo ""
echo "✨ Code Quality:"

# Check if lint script exists and runs
if npm run lint --silent 2>/dev/null; then
    echo "✅ Code linting passed"
else
    echo "❌ Code linting failed or not configured"
fi

# Check if tests exist and pass
if npm run test --silent 2>/dev/null; then
    echo "✅ Tests passed"
else
    echo "❌ Tests failed or not configured"
fi

# Type checking
if npm run type-check --silent 2>/dev/null; then
    echo "✅ Type checking passed"
elif [ -f "tsconfig.json" ]; then
    echo "⚠️  TypeScript configured but type-check script missing"
else
    echo "ℹ️  No TypeScript configuration"
fi

# Bundle size analysis (if applicable)
echo ""
echo "📦 Bundle Analysis:"
if [ -f "webpack.config.js" ] || [ -f "vite.config.js" ] || [ -f "rollup.config.js" ]; then
    echo "ℹ️  Bundler detected - run build for size analysis"
    
    # Check if bundle analyzer is available
    if pnpm list webpack-bundle-analyzer >/dev/null 2>&1; then
        echo "   Analyze with: pnpm run analyze"
    fi
else
    echo "ℹ️  No bundler configuration detected"
fi

# Git status
echo ""
echo "📋 Git Status:"
if git status --porcelain 2>/dev/null | grep -q .; then
    echo "⚠️  Uncommitted changes present"
    git status --short
else
    echo "✅ Working directory clean"
fi

# Performance recommendations
echo ""
echo "🚀 Performance Recommendations:"

# Check for commonly problematic dependencies
HEAVY_DEPS="moment lodash"
for dep in $HEAVY_DEPS; do
    if pnpm list "$dep" >/dev/null 2>&1; then
        case $dep in
            moment)
                echo "⚠️  Consider replacing moment with date-fns or dayjs"
                ;;
            lodash)
                echo "ℹ️  Consider tree-shaking lodash or using lodash-es"
                ;;
        esac
    fi
done

# Check package.json size
PKG_SIZE=$(wc -c < package.json)
if [ "$PKG_SIZE" -gt 5000 ]; then
    echo "⚠️  Large package.json file ($PKG_SIZE bytes) - consider reviewing dependencies"
fi

echo ""
echo "✅ Health check complete!"
```

### Automated Quality Gates

**Add to package.json:**

```json
{
  "scripts": {
    "quality-gate": "pnpm run lint && pnpm run type-check && pnpm run test && pnpm audit --audit-level=high",
    "pre-commit": "lint-staged",
    "pre-push": "pnpm run quality-gate"
  },
  "lint-staged": {
    "*.{js,ts,jsx,tsx}": [
      "eslint --fix",
      "prettier --write"
    ],
    "*.{json,md,yml,yaml}": [
      "prettier --write"
    ],
    "package.json": [
      "sort-package-json"
    ]
  }
}
```

**Husky hooks setup:**

```bash
# Install husky
pnpm add -D husky

# Initialize husky
npx husky install

# Add pre-commit hook
npx husky add .husky/pre-commit "pnpm run pre-commit"

# Add pre-push hook
npx husky add .husky/pre-push "pnpm run quality-gate"
```

## Team Collaboration Patterns

### Project README Template

**Add to each project's README.md:**

```markdown
# Project Name

## Prerequisites

- **Node.js**: Version specified in `.nvmrc` (use `nvm use`)
- **Package Manager**: This project uses pnpm
  ```bash
  npm install -g pnpm
  ```

## Quick Start

```bash
# Clone and navigate
git clone <repository-url>
cd <project-name>

# Use correct Node version
nvm use

# Install dependencies
pnpm install

# Start development server
pnpm run dev
```

## Available Scripts

| Script | Description |
|--------|-------------|
| `pnpm run dev` | Start development server |
| `pnpm run build` | Build for production |
| `pnpm run test` | Run test suite |
| `pnpm run test:watch` | Run tests in watch mode |
| `pnpm run lint` | Check code quality |
| `pnpm run lint:fix` | Fix linting issues |
| `pnpm run type-check` | Check TypeScript types |
| `pnpm run quality-gate` | Run all quality checks |

## Development Workflow

1. **Before Starting Work**:
   ```bash
   git pull origin main
   pnpm install  # Update dependencies if needed
   ```

2. **During Development**:
   ```bash
   pnpm run dev    # Start development server
   pnpm run test:watch  # Keep tests running
   ```

3. **Before Committing**:
   ```bash
   pnpm run quality-gate  # Ensure all checks pass
   ```

4. **Dependencies**:
   ```bash
   pnpm add <package>      # Add runtime dependency
   pnpm add -D <package>   # Add dev dependency
   pnpm audit              # Check for vulnerabilities
   ```

## Project Structure

```
src/
├── components/     # Reusable components
├── services/       # Business logic
├── utils/          # Helper functions
├── types/          # TypeScript definitions
└── tests/          # Test files
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

## Troubleshooting

**Common Issues:**

1. **Node version mismatch**: Run `nvm use`
2. **Lock file conflicts**: Delete `node_modules` and run `pnpm install`
3. **Type errors**: Run `pnpm run type-check` for detailed output
4. **Dependency issues**: Run `pnpm audit --fix`

**Getting Help:**

- Check existing issues in the repository
- Run `check-project-health` for automated diagnostics
- Contact team lead for complex issues
```

### Team Onboarding Checklist

**Create `ONBOARDING.md` for team projects:**

```markdown
# Developer Onboarding Checklist

## Environment Setup

- [ ] **Node.js**: Install via nvm
  ```bash
  curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
  nvm install --lts
  ```

- [ ] **pnpm**: Install package manager
  ```bash
  npm install -g pnpm
  ```

- [ ] **Git Configuration**: Set up user info
  ```bash
  git config --global user.name "Your Name"
  git config --global user.email "your.email@company.com"
  ```

- [ ] **IDE Setup**: Install recommended extensions
  - ESLint
  - Prettier
  - TypeScript and JavaScript Language Features

## Project Setup

- [ ] **Clone Repository**
  ```bash
  git clone <repository-url>
  cd <project-name>
  ```

- [ ] **Environment Configuration**
  ```bash
  nvm use                 # Switch to project Node version
  cp .env.example .env    # Configure environment variables
  pnpm install           # Install dependencies
  ```

- [ ] **Verify Setup**
  ```bash
  pnpm run dev           # Should start without errors
  pnpm run test          # Should pass all tests
  pnpm run lint          # Should pass linting
  pnpm run quality-gate  # Should pass all quality checks
  ```

- [ ] **Development Workflow Test**
  ```bash
  # Make a small change to verify workflow
  git checkout -b test/onboarding-setup
  # Make minor change (add comment to README)
  git add .
  git commit -m "test: verify development setup"
  git push origin test/onboarding-setup
  # Create pull request to verify CI/CD
  ```

## Team Resources

- [ ] **Access Granted**: Confirm access to required services
  - Repository access
  - CI/CD pipelines
  - Development environment
  - Documentation wiki

- [ ] **Communication Channels**: Join team channels
  - Development team chat
  - Project-specific channels
  - Code review notifications

- [ ] **Documentation Review**: Read key documents
  - Architecture overview
  - API documentation
  - Deployment procedures
  - Coding standards

## Verification

- [ ] **Mentor Review**: Schedule setup review with team lead
- [ ] **First Task**: Complete assigned onboarding task
- [ ] **Questions Addressed**: All setup questions resolved

**Setup Complete!** You're ready to start contributing to the project.
```

### Continuous Integration Configuration

**GitHub Actions example (`.github/workflows/ci.yml`):**

```yaml
name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        node-version: [18.x, 20.x]
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v4
    
    - name: Setup Node.js
      uses: actions/setup-node@v4
      with:
        node-version: ${{ matrix.node-version }}
        cache: 'pnpm'
    
    - name: Install pnpm
      uses: pnpm/action-setup@v2
      with:
        version: 8
    
    - name: Install dependencies
      run: pnpm install --frozen-lockfile
    
    - name: Type check
      run: pnpm run type-check
    
    - name: Lint
      run: pnpm run lint
    
    - name: Test
      run: pnpm run test:coverage
    
    - name: Build
      run: pnpm run build
    
    - name: Security audit
      run: pnpm audit --audit-level=high
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage/lcov.info
```

## Automation Scripts

### Bulk Project Management

**Create `~/bin/manage-all-projects`:**

```bash
#!/bin/bash

PROJECTS_DIR="$HOME/Development/personal/projects"
ACTION=${1:-"status"}

if [ ! -d "$PROJECTS_DIR" ]; then
    echo "❌ Projects directory not found: $PROJECTS_DIR"
    exit 1
fi

echo "🔍 Managing all projects in $PROJECTS_DIR"
echo "Action: $ACTION"
echo "======================================="

find "$PROJECTS_DIR" -name "package.json" -not -path "*/node_modules/*" | while read -r pkg; do
    PROJECT_DIR=$(dirname "$pkg")
    PROJECT_NAME=$(basename "$PROJECT_DIR")
    
    echo ""
    echo "📦 $PROJECT_NAME"
    echo "   📂 $PROJECT_DIR"
    
    cd "$PROJECT_DIR"
    
    case $ACTION in
        "status"|"s")
            # Project status
            if [ -f ".nvmrc" ]; then
                echo "   📋 Node: $(cat .nvmrc)"
            fi
            
            if [ -f "pnpm-lock.yaml" ]; then
                echo "   📦 Package manager: pnpm"
            elif [ -f "yarn.lock" ]; then
                echo "   📦 Package manager: yarn"
            elif [ -f "package-lock.json" ]; then
                echo "   📦 Package manager: npm"
            fi
            
            # Git status
            if git status --porcelain 2>/dev/null | grep -q .; then
                echo "   📝 Git: uncommitted changes"
            else
                echo "   📝 Git: clean"
            fi
            ;;
            
        "audit"|"a")
            # Security audit
            echo "   🔒 Running security audit..."
            if pnpm audit --audit-level=high >/dev/null 2>&1; then
                echo "   ✅ No high/critical vulnerabilities"
            else
                echo "   🚨 Vulnerabilities found!"
                pnpm audit --audit-level=high --summary
            fi
            ;;
            
        "outdated"|"o")
            # Check outdated packages
            echo "   📅 Checking for outdated packages..."
            OUTDATED=$(pnpm outdated --depth=0 2>/dev/null | grep -v "Package" | wc -l)
            if [ "$OUTDATED" -gt 0 ]; then
                echo "   ⚠️  $OUTDATED packages outdated"
            else
                echo "   ✅ All packages current"
            fi
            ;;
            
        "test"|"t")
            # Run tests
            echo "   🧪 Running tests..."
            if pnpm test >/dev/null 2>&1; then
                echo "   ✅ Tests passed"
            else
                echo "   ❌ Tests failed"
            fi
            ;;
            
        "clean"|"c")
            # Clean node_modules and reinstall
            echo "   🧹 Cleaning and reinstalling..."
            rm -rf node_modules
            if pnpm install >/dev/null 2>&1; then
                echo "   ✅ Clean install successful"
            else
                echo "   ❌ Clean install failed"
            fi
            ;;
            
        "update"|"u")
            # Update dependencies
            echo "   🔄 Updating dependencies..."
            if pnpm update >/dev/null 2>&1; then
                echo "   ✅ Dependencies updated"
            else
                echo "   ❌ Update failed"
            fi
            ;;
            
        *)
            echo "   ❓ Unknown action: $ACTION"
            echo "   Available actions: status, audit, outdated, test, clean, update"
            ;;
    esac
done

echo ""
echo "✅ Bulk operation complete!"
echo ""
echo "Usage: manage-all-projects [action]"
echo "Actions:"
echo "  status (s)   - Show project status (default)"
echo "  audit (a)    - Run security audits"
echo "  outdated (o) - Check for outdated packages"
echo "  test (t)     - Run tests"
echo "  clean (c)    - Clean and reinstall dependencies"
echo "  update (u)   - Update all dependencies"
```

### Project Backup and Sync

**Create `~/bin/backup-projects`:**

```bash
#!/bin/bash

PROJECTS_DIR="$HOME/Development/personal/projects"
BACKUP_DIR="$HOME/Development/backups/$(date +%Y-%m-%d)"
EXCLUDE_PATTERNS="node_modules|dist|build|coverage|.git"

echo "📦 Backing up projects to $BACKUP_DIR"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Find all project directories
find "$PROJECTS_DIR" -name "package.json" -not -path "*/node_modules/*" | while read -r pkg; do
    PROJECT_DIR=$(dirname "$pkg")
    PROJECT_NAME=$(basename "$PROJECT_DIR")
    
    echo "💾 Backing up $PROJECT_NAME..."
    
    # Create project backup using rsync to exclude large directories
    rsync -av \
        --exclude="node_modules" \
        --exclude="dist" \
        --exclude="build" \
        --exclude="coverage" \
        --exclude=".git" \
        --exclude="*.log" \
        "$PROJECT_DIR/" "$BACKUP_DIR/$PROJECT_NAME/"
    
    # Create a manifest of the original project
    cd "$PROJECT_DIR"
    echo "Project: $PROJECT_NAME" > "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
    echo "Backup Date: $(date)" >> "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
    echo "Original Path: $PROJECT_DIR" >> "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
    echo "Node Version: $(cat .nvmrc 2>/dev/null || node --version)" >> "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
    echo "Git Remote: $(git remote get-url origin 2>/dev/null || 'No remote')" >> "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
    echo "Git Branch: $(git branch --show-current 2>/dev/null || 'No git')" >> "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
    echo "Dependencies: $(jq -r '.dependencies | length' package.json 2>/dev/null || 0)" >> "$BACKUP_DIR/$PROJECT_NAME/BACKUP_INFO.txt"
done

# Create archive
echo "📦 Creating archive..."
cd "$HOME/Development/backups"
tar -czf "projects-backup-$(date +%Y-%m-%d).tar.gz" "$(basename "$BACKUP_DIR")"

# Cleanup old backups (keep last 7 days)
find "$HOME/Development/backups" -name "projects-backup-*.tar.gz" -mtime +7 -delete

echo "✅ Backup complete!"
echo "📁 Archive: $HOME/Development/backups/projects-backup-$(date +%Y-%m-%d).tar.gz"
```

### Development Environment Health Dashboard

**Create `~/bin/dev-dashboard`:**

```bash
#!/bin/bash

echo "🖥️  Development Environment Dashboard"
echo "====================================="

# System info
echo "💻 System Information:"
echo "   OS: $(uname -s) $(uname -r)"
echo "   Shell: $SHELL"
echo "   Terminal: $TERM_PROGRAM"

# Node.js environment
echo ""
echo "📦 Node.js Environment:"
echo "   Current Node: $(node --version)"
echo "   Current npm: $(npm --version)"
echo "   Current pnpm: $(pnpm --version 2>/dev/null || echo 'Not installed')"
echo "   Available Node versions: $(nvm list | grep -c 'v')"

# Global packages
echo ""
echo "🌐 Global Packages:"
GLOBAL_COUNT=$(pnpm list -g --depth=0 2>/dev/null | grep -v "Legend" | wc -l)
echo "   Installed: $GLOBAL_COUNT packages"

# Project statistics
echo ""
echo "📊 Project Statistics:"
PROJECTS_DIR="$HOME/Development/personal/projects"
if [ -d "$PROJECTS_DIR" ]; then
    PROJECT_COUNT=$(find "$PROJECTS_DIR" -name "package.json" -not -path "*/node_modules/*" | wc -l)
    echo "   Total projects: $PROJECT_COUNT"
    
    # Count by package manager
    PNPM_COUNT=$(find "$PROJECTS_DIR" -name "pnpm-lock.yaml" | wc -l)
    NPM_COUNT=$(find "$PROJECTS_DIR" -name "package-lock.json" | wc -l)
    YARN_COUNT=$(find "$PROJECTS_DIR" -name "yarn.lock" | wc -l)
    
    echo "   Using pnpm: $PNPM_COUNT"
    echo "   Using npm: $NPM_COUNT"
    echo "   Using yarn: $YARN_COUNT"
    
    # Projects with issues
    echo ""
    echo "🚨 Projects Needing Attention:"
    
    find "$PROJECTS_DIR" -name "package.json" -not -path "*/node_modules/*" | while read -r pkg; do
        PROJECT_DIR=$(dirname "$pkg")
        PROJECT_NAME=$(basename "$PROJECT_DIR")
        
        cd "$PROJECT_DIR"
        
        ISSUES=""
        
        # Check for security vulnerabilities
        if ! pnpm audit --audit-level=high >/dev/null 2>&1; then
            ISSUES="$ISSUES security"
        fi
        
        # Check for outdated packages
        OUTDATED=$(pnpm outdated --depth=0 2>/dev/null | grep -v "Package" | wc -l)
        if [ "$OUTDATED" -gt 5 ]; then
            ISSUES="$ISSUES outdated($OUTDATED)"
        fi
        
        # Check for uncommitted changes
        if git status --porcelain 2>/dev/null | grep -q .; then
            ISSUES="$ISSUES uncommitted"
        fi
        
        if [ -n "$ISSUES" ]; then
            echo "   ⚠️  $PROJECT_NAME:$ISSUES"
        fi
    done
fi

# Disk usage
echo ""
echo "💾 Disk Usage:"
DEV_SIZE=$(du -sh ~/Development 2>/dev/null | cut -f1)
echo "   Development directory: $DEV_SIZE"

NODE_MODULES_SIZE=$(find ~/Development -name "node_modules" -type d -exec du -sh {} + 2>/dev/null | awk '{sum+=$1} END {print sum "M"}' 2>/dev/null || echo "Unknown")
echo "   Total node_modules: $NODE_MODULES_SIZE"

# Recent activity
echo ""
echo "📈 Recent Activity (last 7 days):"
RECENT_COMMITS=$(find ~/Development -name ".git" -type d -exec sh -c 'cd "$1/.." && git log --since="7 days ago" --oneline 2>/dev/null | wc -l' _ {} \; | awk '{sum+=$1} END {print sum}')
echo "   Git commits: $RECENT_COMMITS"

# Quick actions
echo ""
echo "🔧 Quick Actions:"
echo "   audit-project [path]        - Audit specific project"
echo "   manage-all-projects status  - Check all project status"
echo "   dev-maintenance            - Run maintenance tasks"
echo "   backup-projects            - Backup all projects"
echo "   update-project [path]      - Update project dependencies"

echo ""
echo "✅ Dashboard complete!"
```

## Migration Checklist

### Complete Project Migration Checklist

Use this checklist for each existing project:

**📋 Pre-Migration Assessment**
- [ ] **Backup project**: `cp -r project-name project-name-backup`
- [ ] **Document current state**: Note current Node version, dependencies, issues
- [ ] **Run audit script**: `audit-project`
- [ ] **Check git status**: Commit or stash uncommitted changes

**🔧 Core Migration**
- [ ] **Add .nvmrc**: `echo "$(node --version)" > .nvmrc`
- [ ] **Migrate to pnpm**: `migrate-to-pnpm`
- [ ] **Standardize structure**: `standardize-project`
- [ ] **Update package.json scripts**: Add standard scripts from template
- [ ] **Add engine constraints**: Specify Node and pnpm versions

**⚙️ Configuration**
- [ ] **ESLint config**: Copy from template or create project-specific
- [ ] **Prettier config**: Ensure consistent formatting
- [ ] **TypeScript config**: Update tsconfig.json if applicable
- [ ] **Git hooks**: Set up husky and lint-staged
- [ ] **Environment files**: Create .env.example, update .gitignore

**🧪 Quality Assurance**
- [ ] **Install dependencies**: `pnpm install`
- [ ] **Run tests**: `pnpm test`
- [ ] **Check linting**: `pnpm run lint`
- [ ] **Type checking**: `pnpm run type-check`
- [ ] **Security audit**: `pnpm audit`
- [ ] **Build process**: `pnpm run build`

**📝 Documentation**
- [ ] **Update README**: Add setup instructions, scripts documentation
- [ ] **Document changes**: Note what was migrated and why
- [ ] **Team notification**: Inform team members of changes
- [ ] **CI/CD update**: Update deployment scripts if needed

**✅ Verification**
- [ ] **Clean install test**: Delete node_modules, run `pnpm install`
- [ ] **Fresh clone test**: Clone to new directory and verify setup
- [ ] **Health check**: `check-project-health`
- [ ] **Remove backup**: Delete backup after successful verification

**📊 Post-Migration**
- [ ] **Monitor for issues**: Watch for any problems in first week
- [ ] **Team feedback**: Gather feedback from team members
- [ ] **Process refinement**: Update migration process based on lessons learned
- [ ] **Template updates**: Apply improvements to project templates

### Rollback Plan

If migration fails:

```bash
# Emergency rollback script
#!/bin/bash

PROJECT_NAME=${1:-$(basename $(pwd))}
BACKUP_DIR="../${PROJECT_NAME}-backup"

if [ -d "$BACKUP_DIR" ]; then
    echo "🔄 Rolling back $PROJECT_NAME..."
    
    # Save any important changes
    cp package.json package.json.migration-attempt 2>/dev/null
    cp pnpm-lock.yaml pnpm-lock.yaml.migration-attempt 2>/dev/null
    
    # Restore from backup
    rm -rf node_modules package-lock.json pnpm-lock.yaml yarn.lock
    cp -r "$BACKUP_DIR/"* .
    
    # Reinstall with original package manager
    if [ -f "package-lock.json" ]; then
        npm install
    elif [ -f "yarn.lock" ]; then
        yarn install
    else
        pnpm install
    fi
    
    echo "✅ Rollback complete"
    echo "💾 Migration attempt files saved with .migration-attempt suffix"
else
    echo "❌ No backup found at $BACKUP_DIR"
fi
```

This comprehensive guide provides everything you need to effectively manage npm dependencies across all your projects while maintaining consistency with your global development setup. The scripts and workflows can be customized based on your specific needs and team requirements.
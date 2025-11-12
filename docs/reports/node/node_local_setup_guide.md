# Ultimate Node.js Local Development Setup Guide

## Table of Contents
1. [Overview](#overview)
2. [Essential Global Setup](#essential-global-setup)
3. [Directory Structure & Organization](#directory-structure--organization)
4. [Development Environment Configuration](#development-environment-configuration)
5. [Project Template System](#project-template-system)
6. [Quality & Consistency Tools](#quality--consistency-tools)
7. [Monitoring & Maintenance](#monitoring--maintenance)
8. [Implementation Roadmap](#implementation-roadmap)
9. [Node.js Integration Strategies](#nodejs-integration-strategies)
10. [Troubleshooting & FAQ](#troubleshooting--faq)

## Overview

This guide establishes a professional-grade Node.js development environment that will serve as the foundation for all your JavaScript/TypeScript projects. The setup emphasizes consistency, efficiency, and scalability across projects while maintaining flexibility for different use cases.

**Benefits of This Setup:**
- ⚡ Consistent development experience across all projects
- 🚀 Rapid project initialization (under 30 seconds)
- 🔧 Automated code quality and formatting
- 📦 Efficient package management and dependency handling
- 🔄 Seamless Node version switching
- 🛠️ Reusable templates and tooling

## Essential Global Setup

### 1. Node Version Management (Critical)

**Install Node Version Manager (nvm):**

```bash
# Install nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# Restart your terminal or source your profile
source ~/.bashrc  # or ~/.zshrc

# Install and set up LTS Node
nvm install --lts
nvm use --lts
nvm alias default node
```

**Configure Shell Profile:**

```bash
# Add to ~/.zshrc or ~/.bashrc
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"
```

**Why This Matters:** Different projects require different Node versions. nvm prevents version conflicts and enables seamless switching between projects with different requirements.

### 2. Package Manager Strategy

**Install pnpm (Recommended):**

```bash
# Install pnpm globally
npm install -g pnpm

# Verify installation
pnpm --version
```

**Alternative: Yarn**

```bash
# If you prefer Yarn
npm install -g yarn
yarn --version
```

**Key Advantages of pnpm:**
- 50% faster installation times
- Uses 50% less disk space through content-addressable storage
- Strict dependency resolution prevents phantom dependencies
- Built-in monorepo support

### 3. Essential Global Tools

```bash
# Development essentials
pnpm add -g typescript ts-node
pnpm add -g nodemon pm2
pnpm add -g @nestjs/cli create-react-app
pnpm add -g serve http-server

# Code quality tools
pnpm add -g eslint prettier
pnpm add -g commitizen cz-conventional-changelog
pnpm add -g @commitlint/cli @commitlint/config-conventional

# Utility tools
pnpm add -g npm-check-updates    # Update dependencies
pnpm add -g tldr                 # Better man pages
pnpm add -g tree-cli             # Directory visualization
pnpm add -g npm-name-cli         # Check npm package name availability
```

## Directory Structure & Organization

### Recommended Project Organization

```
~/Development/
├── personal/                    # Personal projects
│   ├── templates/              # Boilerplate projects
│   │   ├── node-api/          # Express API template
│   │   ├── react-app/         # React frontend template
│   │   ├── fullstack/         # Full-stack template
│   │   ├── cli-tool/          # CLI application template
│   │   └── library/           # npm package template
│   ├── experiments/           # Quick tests and learning projects
│   └── projects/              # Active personal projects
├── work/                      # Work-related projects
├── learning/                  # Tutorials, courses, practice code
├── tools/                     # Custom scripts and utilities
└── archives/                  # Completed/deprecated projects
```

### Create Directory Structure

```bash
# Create the directory structure
mkdir -p ~/Development/{personal/{templates,experiments,projects},work,learning,tools,archives}

# Create bin directory for custom scripts
mkdir -p ~/bin
```

## Development Environment Configuration

### Global Configuration Files

**Git Configuration (~/.gitconfig):**

```ini
[user]
    name = Your Name
    email = your.email@example.com

[init]
    defaultBranch = main

[pull]
    rebase = false

[core]
    editor = code --wait
    autocrlf = input

[alias]
    st = status
    co = checkout
    br = branch
    ci = commit
    unstage = reset HEAD --
    last = log -1 HEAD
    visual = !gitk
    lg = log --oneline --graph --decorate --all
```

**npm Configuration (~/.npmrc):**

```ini
registry=https://registry.npmjs.org/
save-exact=true
engine-strict=true
fund=false
audit-level=moderate
```

### Shell Enhancement

**Option 1: Oh My Zsh (Feature-rich)**

```bash
# Install Oh My Zsh
sh -c "$(curl -fsSL https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"

# Recommended plugins in ~/.zshrc
plugins=(git node npm nvm docker docker-compose)
```

**Option 2: Starship (Minimal & Fast)**

```bash
# Install Starship
curl -sS https://starship.rs/install.sh | sh

# Add to ~/.zshrc or ~/.bashrc
eval "$(starship init zsh)"  # or bash
```

### Essential Shell Aliases

**Add to ~/.zshrc or ~/.bashrc:**

```bash
# Directory navigation
alias ll='ls -alF'
alias la='ls -A'
alias l='ls -CF'
alias ..='cd ..'
alias ...='cd ../..'
alias ....='cd ../../..'

# Node/npm shortcuts
alias ni='pnpm install'
alias nr='pnpm run'
alias ns='pnpm start'
alias nt='pnpm test'
alias nb='pnpm run build'
alias nrd='pnpm run dev'
alias nw='pnpm run watch'

# Git shortcuts
alias gs='git status'
alias ga='git add'
alias gaa='git add .'
alias gc='git commit'
alias gcm='git commit -m'
alias gp='git push'
alias gl='git pull'
alias gco='git checkout'
alias gb='git branch'

# Development shortcuts
alias c='code .'
alias serve='http-server -p 8080'
alias killport='function _killport(){ lsof -ti:$1 | xargs kill -9; }; _killport'
```

### Environment Variables

**Global Environment Variables (~/.zshrc or ~/.bashrc):**

```bash
# Editor configuration
export EDITOR="code --wait"
export VISUAL="code --wait"

# Node environment
export NODE_ENV="development"
export DEFAULT_PORT=3000

# Path additions
export PATH="$HOME/bin:$PATH"
export PATH="$HOME/.local/bin:$PATH"

# Development directories
export DEV_DIR="$HOME/Development"
export TEMPLATES_DIR="$DEV_DIR/personal/templates"
```

### Per-Project Environment with direnv

**Install direnv:**

```bash
# macOS
brew install direnv

# Ubuntu/Debian
sudo apt install direnv

# Add to shell profile
echo 'eval "$(direnv hook zsh)"' >> ~/.zshrc  # or ~/.bashrc
```

**Example .envrc file:**

```bash
export NODE_ENV=development
export PORT=3001
export DB_URL=postgresql://localhost:5432/myapp
export JWT_SECRET=your-jwt-secret-here
export LOG_LEVEL=debug
```

## Project Template System

### Template Structure

**API Template (~/Development/personal/templates/node-api/):**

```
node-api-template/
├── src/
│   ├── controllers/
│   │   └── index.ts
│   ├── middleware/
│   │   ├── auth.ts
│   │   ├── error.ts
│   │   └── validation.ts
│   ├── routes/
│   │   └── index.ts
│   ├── services/
│   │   └── index.ts
│   ├── utils/
│   │   └── logger.ts
│   ├── types/
│   │   └── index.ts
│   └── app.ts
├── tests/
│   ├── unit/
│   ├── integration/
│   └── setup.ts
├── docs/
│   └── API.md
├── .env.example
├── .env.test
├── .gitignore
├── .eslintrc.js
├── .prettierrc
├── .nvmrc
├── package.json
├── tsconfig.json
├── jest.config.js
├── docker-compose.yml
├── Dockerfile
└── README.md
```

**Template package.json:**

```json
{
  "name": "project-name",
  "version": "1.0.0",
  "description": "Project description",
  "main": "dist/app.js",
  "scripts": {
    "start": "node dist/app.js",
    "dev": "nodemon src/app.ts",
    "build": "tsc",
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage",
    "lint": "eslint src/**/*.ts",
    "lint:fix": "eslint src/**/*.ts --fix",
    "format": "prettier --write src/**/*.ts",
    "prepare": "husky install",
    "docker:build": "docker build -t project-name .",
    "docker:run": "docker run -p 3000:3000 project-name"
  },
  "dependencies": {
    "express": "^4.18.2",
    "cors": "^2.8.5",
    "helmet": "^7.0.0",
    "compression": "^1.7.4",
    "dotenv": "^16.3.1"
  },
  "devDependencies": {
    "@types/node": "^20.4.5",
    "@types/express": "^4.17.17",
    "@types/cors": "^2.8.13",
    "@types/compression": "^1.7.2",
    "@typescript-eslint/eslint-plugin": "^6.2.1",
    "@typescript-eslint/parser": "^6.2.1",
    "eslint": "^8.46.0",
    "prettier": "^3.0.0",
    "typescript": "^5.1.6",
    "nodemon": "^3.0.1",
    "ts-node": "^10.9.1",
    "jest": "^29.6.2",
    "@types/jest": "^29.5.3",
    "ts-jest": "^29.1.1",
    "supertest": "^6.3.3",
    "@types/supertest": "^2.0.12",
    "husky": "^8.0.3",
    "lint-staged": "^13.2.3"
  },
  "engines": {
    "node": ">=18.0.0",
    "pnpm": ">=8.0.0"
  }
}
```

### Project Creation Script

**Create ~/bin/create-project:**

```bash
#!/bin/bash

# Usage: create-project <project-name> <template-type> [destination]

PROJECT_NAME=$1
TEMPLATE=$2
DESTINATION=${3:-"$HOME/Development/personal/projects"}

if [ -z "$PROJECT_NAME" ] || [ -z "$TEMPLATE" ]; then
    echo "Usage: create-project <project-name> <template-type> [destination]"
    echo "Available templates:"
    ls "$HOME/Development/personal/templates"
    exit 1
fi

TEMPLATE_PATH="$HOME/Development/personal/templates/$TEMPLATE"
PROJECT_PATH="$DESTINATION/$PROJECT_NAME"

if [ ! -d "$TEMPLATE_PATH" ]; then
    echo "Template '$TEMPLATE' not found!"
    exit 1
fi

if [ -d "$PROJECT_PATH" ]; then
    echo "Project '$PROJECT_NAME' already exists!"
    exit 1
fi

echo "Creating project '$PROJECT_NAME' from template '$TEMPLATE'..."

# Copy template
cp -r "$TEMPLATE_PATH" "$PROJECT_PATH"

# Navigate to project
cd "$PROJECT_PATH"

# Update package.json name
if [ -f "package.json" ]; then
    sed -i.bak "s/\"name\": \".*\"/\"name\": \"$PROJECT_NAME\"/" package.json
    rm package.json.bak
fi

# Install dependencies
echo "Installing dependencies..."
pnpm install

# Initialize git
git init
git add .
git commit -m "feat: initial commit from $TEMPLATE template"

# Open in editor
code .

echo "✅ Project '$PROJECT_NAME' created successfully!"
echo "📂 Location: $PROJECT_PATH"
```

**Make script executable:**

```bash
chmod +x ~/bin/create-project
```

### Template Management Script

**Create ~/bin/manage-templates:**

```bash
#!/bin/bash

TEMPLATES_DIR="$HOME/Development/personal/templates"

case $1 in
    "list"|"ls")
        echo "Available templates:"
        ls -1 "$TEMPLATES_DIR"
        ;;
    "create")
        TEMPLATE_NAME=$2
        if [ -z "$TEMPLATE_NAME" ]; then
            echo "Usage: manage-templates create <template-name>"
            exit 1
        fi
        mkdir -p "$TEMPLATES_DIR/$TEMPLATE_NAME"
        echo "Template '$TEMPLATE_NAME' created at $TEMPLATES_DIR/$TEMPLATE_NAME"
        ;;
    "update")
        TEMPLATE_NAME=$2
        if [ -z "$TEMPLATE_NAME" ]; then
            echo "Usage: manage-templates update <template-name>"
            exit 1
        fi
        cd "$TEMPLATES_DIR/$TEMPLATE_NAME"
        pnpm update
        echo "Template '$TEMPLATE_NAME' dependencies updated"
        ;;
    *)
        echo "Usage: manage-templates {list|create|update} [template-name]"
        echo "Commands:"
        echo "  list     - List all available templates"
        echo "  create   - Create a new template directory"
        echo "  update   - Update template dependencies"
        ;;
esac
```

```bash
chmod +x ~/bin/manage-templates
```

## Quality & Consistency Tools

### Global ESLint Configuration

**Create ~/.eslintrc.json:**

```json
{
  "env": {
    "es2022": true,
    "node": true
  },
  "extends": [
    "eslint:recommended",
    "@typescript-eslint/recommended"
  ],
  "parser": "@typescript-eslint/parser",
  "parserOptions": {
    "ecmaVersion": "latest",
    "sourceType": "module"
  },
  "plugins": ["@typescript-eslint"],
  "rules": {
    "no-console": "warn",
    "prefer-const": "error",
    "no-var": "error",
    "object-shorthand": "error",
    "prefer-template": "error",
    "@typescript-eslint/no-unused-vars": "error",
    "@typescript-eslint/explicit-function-return-type": "warn",
    "@typescript-eslint/no-explicit-any": "warn"
  }
}
```

### Global Prettier Configuration

**Create ~/.prettierrc:**

```json
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 80,
  "tabWidth": 2,
  "useTabs": false,
  "bracketSpacing": true,
  "arrowParens": "avoid"
}
```

### Git Hooks Configuration

**Template .huskyrc.json:**

```json
{
  "hooks": {
    "pre-commit": "lint-staged",
    "commit-msg": "commitlint -E HUSKY_GIT_PARAMS"
  }
}
```

**Template lint-staged configuration in package.json:**

```json
{
  "lint-staged": {
    "*.{js,ts,jsx,tsx}": [
      "eslint --fix",
      "prettier --write"
    ],
    "*.{json,md,yml,yaml}": [
      "prettier --write"
    ]
  }
}
```

### Commitlint Configuration

**Create commitlint.config.js in templates:**

```javascript
module.exports = {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [
      2,
      'always',
      [
        'build',
        'chore',
        'ci',
        'docs',
        'feat',
        'fix',
        'perf',
        'refactor',
        'revert',
        'style',
        'test'
      ]
    ]
  }
};
```

## Monitoring & Maintenance

### System Health Check Script

**Create ~/bin/dev-health-check:**

```bash
#!/bin/bash

echo "🔍 Development Environment Health Check"
echo "======================================"

# Node.js version
echo "📦 Node.js: $(node --version)"
echo "📦 npm: $(npm --version)"
echo "📦 pnpm: $(pnpm --version 2>/dev/null || echo 'Not installed')"

# Git version
echo "🔧 Git: $(git --version)"

# Code editor
if command -v code &> /dev/null; then
    echo "💻 VS Code: $(code --version | head -1)"
else
    echo "💻 VS Code: Not installed"
fi

# Global packages
echo ""
echo "🌐 Global Node packages:"
pnpm list -g --depth=0 2>/dev/null | grep -E "(typescript|eslint|prettier|nodemon)" || echo "None of the expected packages found"

# Available Node versions
echo ""
echo "🔄 Available Node versions:"
nvm list 2>/dev/null | head -5

# Disk space in Development directory
echo ""
echo "💾 Development directory size:"
du -sh ~/Development 2>/dev/null || echo "~/Development not found"

echo ""
echo "✅ Health check complete!"
```

### Maintenance Script

**Create ~/bin/dev-maintenance:**

```bash
#!/bin/bash

echo "🔧 Running development environment maintenance..."

# Update global packages
echo "📦 Updating global packages..."
pnpm update -g

# Clean package manager cache
echo "🧹 Cleaning package manager cache..."
pnpm store prune
npm cache clean --force 2>/dev/null

# Update Node.js to latest LTS
echo "🔄 Checking for Node.js updates..."
nvm install --lts --reinstall-packages-from=current
nvm alias default node

# Git maintenance
echo "🗂️  Running git maintenance on templates..."
for template in ~/Development/personal/templates/*/; do
    if [ -d "$template/.git" ]; then
        echo "Cleaning $(basename "$template")..."
        (cd "$template" && git gc --quiet)
    fi
done

# Clean old log files
echo "📝 Cleaning old log files..."
find ~/Development -name "*.log" -type f -mtime +30 -delete 2>/dev/null

# Security audit
echo "🔒 Running security audit..."
pnpm audit --fix 2>/dev/null || echo "No global security issues found"

echo "✅ Maintenance complete!"
```

### Make scripts executable:

```bash
chmod +x ~/bin/dev-health-check
chmod +x ~/bin/dev-maintenance
```

## Implementation Roadmap

### Week 1: Foundation Setup

**Day 1-2: Core Installation**
- [ ] Install nvm and Node.js LTS
- [ ] Install pnpm as package manager
- [ ] Set up directory structure
- [ ] Configure Git globally

**Day 3-4: Shell Configuration**
- [ ] Install and configure Oh My Zsh or Starship
- [ ] Add essential aliases to shell profile
- [ ] Install and configure direnv
- [ ] Test environment variable loading

**Day 5-7: Global Tools**
- [ ] Install essential global packages
- [ ] Configure ESLint and Prettier globally
- [ ] Create custom scripts in ~/bin
- [ ] Test basic workflow

### Week 2: Templates and Automation

**Day 1-3: Template Creation**
- [ ] Create basic API template
- [ ] Create frontend template (React/Vue)
- [ ] Set up template package.json files
- [ ] Configure TypeScript for templates

**Day 4-5: Project Automation**
- [ ] Create project creation script
- [ ] Test template instantiation
- [ ] Set up git hooks in templates
- [ ] Configure automated linting and formatting

**Day 6-7: Quality Tools**
- [ ] Set up commit message linting
- [ ] Configure pre-commit hooks
- [ ] Test code quality pipeline
- [ ] Create template README files

### Week 3: Monitoring and Optimization

**Day 1-3: Health Monitoring**
- [ ] Create health check script
- [ ] Set up maintenance routines
- [ ] Configure automated updates
- [ ] Test disaster recovery

**Day 4-5: Workflow Optimization**
- [ ] Optimize shell startup time
- [ ] Create workflow shortcuts
- [ ] Set up VS Code integration
- [ ] Configure debugging setup

**Day 6-7: Documentation and Testing**
- [ ] Document custom workflows
- [ ] Test setup on clean machine
- [ ] Create troubleshooting guide
- [ ] Share setup with team

### Validation Checklist

After completing the setup, verify these capabilities:

- [ ] Switch Node versions with `nvm use X.X.X`
- [ ] Create new project with `create-project myapp node-api`
- [ ] Global tools work from any directory
- [ ] Code formatting happens automatically on save
- [ ] Git commits follow conventional format
- [ ] Health check script runs without errors
- [ ] Templates include all necessary configuration
- [ ] Project builds and tests pass out of the box

## Node.js Integration Strategies

### When to Use Node.js

**Ideal Use Cases:**
- **API Development**: REST APIs, GraphQL servers, microservices
- **Full-Stack JavaScript**: Same language across frontend and backend
- **Real-time Applications**: WebSocket servers, chat applications, live data
- **Development Tooling**: Build tools, CLI applications, automation scripts
- **Rapid Prototyping**: Quick MVP development and validation

**Performance Considerations:**
- **Excellent for I/O-intensive operations**
- **Great for handling concurrent connections**
- **Single-threaded nature suits event-driven architecture**

### When to Consider Alternatives

**Avoid Node.js for:**
- **CPU-intensive tasks**: Image processing, complex algorithms, scientific computing
- **Memory-heavy operations**: Large dataset processing, ML training
- **When team expertise lies elsewhere**: Leverage existing Python/Java/Go skills

### Architecture Patterns

**Pattern 1: Node.js as Primary Backend**

```javascript
// Clean architecture example
// src/
//   ├── controllers/     # HTTP request handling
//   ├── services/        # Business logic
//   ├── repositories/    # Data access layer
//   ├── middleware/      # Cross-cutting concerns
//   ├── types/           # TypeScript definitions
//   └── utils/           # Helper functions

// Example service layer
export class UserService {
  constructor(
    private userRepository: UserRepository,
    private emailService: EmailService
  ) {}
  
  async createUser(userData: CreateUserDto): Promise<User> {
    // Validation
    await this.validateUserData(userData);
    
    // Business logic
    const user = await this.userRepository.create({
      ...userData,
      createdAt: new Date(),
      isActive: true
    });
    
    // Side effects
    await this.emailService.sendWelcomeEmail(user.email);
    
    return user;
  }
}
```

**Pattern 2: Node.js for API Gateway + Microservices**

```yaml
# docker-compose.yml
services:
  api-gateway:
    build: ./gateway
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=production
  
  user-service:
    build: ./services/user
    environment:
      - NODE_ENV=production
      - DB_URL=postgresql://postgres:password@user-db:5432/users
  
  notification-service:
    build: ./services/notification
    environment:
      - NODE_ENV=production
      - REDIS_URL=redis://redis:6379
```

**Pattern 3: Node.js for Tooling + Alternative Backend**

```json
// package.json - Node for dev tools, other tech for backend
{
  "scripts": {
    "dev": "concurrently \"pnpm run frontend\" \"python manage.py runserver\"",
    "build": "webpack --mode production",
    "test": "jest",
    "lint": "eslint src/",
    "format": "prettier --write src/",
    "deploy": "docker-compose up -d"
  }
}
```

### Production Considerations

**Performance Optimization:**

```javascript
// Production-ready Express setup
import express from 'express';
import helmet from 'helmet';
import compression from 'compression';
import rateLimit from 'express-rate-limit';
import cors from 'cors';

const app = express();

// Security middleware
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
      scriptSrc: ["'self'"],
      imgSrc: ["'self'", "data:", "https:"]
    }
  }
}));

// Performance middleware
app.use(compression());
app.use(rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // limit each IP to 100 requests per windowMs
  message: 'Too many requests from this IP'
}));

// CORS configuration
app.use(cors({
  origin: process.env.ALLOWED_ORIGINS?.split(',') || 'http://localhost:3000',
  credentials: true
}));

// Health check endpoint
app.get('/health', (req, res) => {
  res.status(200).json({
    status: 'OK',
    timestamp: new Date().toISOString(),
    version: process.env.npm_package_version
  });
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('SIGTERM received, shutting down gracefully');
  server.close(() => {
    console.log('Process terminated');
  });
});
```

## Troubleshooting & FAQ

### Common Issues and Solutions

**Issue: nvm command not found**
```bash
# Solution: Add nvm to your shell profile
echo 'export NVM_DIR="$HOME/.nvm"' >> ~/.zshrc
echo '[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"' >> ~/.zshrc
source ~/.zshrc
```

**Issue: Global packages not found after Node version switch**
```bash
# Solution: Reinstall packages for new Node version
nvm install node --reinstall-packages-from=current
```

**Issue: Permission errors with global installs**
```bash
# Solution: Configure npm to use different directory
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.zshrc
```

**Issue: TypeScript compilation errors in templates**
```bash
# Solution: Ensure consistent TypeScript versions
pnpm add -g typescript@latest
# In project: pnpm add -D typescript@latest
```

**Issue: Git hooks not running**
```bash
# Solution: Ensure hooks are executable
chmod +x .git/hooks/*
# Or reinstall husky
pnpm add -D husky
npx husky install
```

### Performance Optimization Tips

**Speed up shell startup:**
```bash
# Add to ~/.zshrc - lazy load nvm
lazy_load_nvm() {
  unset -f nvm node npm npx
  export NVM_DIR="$HOME/.nvm"
  [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
}

nvm() {
  lazy_load_nvm
  nvm $@
}

node() {
  lazy_load_nvm
  node $@
}

npm() {
  lazy_load_nvm
  npm $@
}
```

**Optimize pnpm performance:**
```bash
# Add to ~/.pnpmrc
store-dir=~/.pnpm-store
verify-store-integrity=false
```

### Backup and Recovery

**Backup your configuration:**
```bash
#!/bin/bash
# Create backup script
BACKUP_DIR="$HOME/dev-setup-backup"
mkdir -p "$BACKUP_DIR"

# Copy configuration files
cp ~/.zshrc "$BACKUP_DIR/"
cp ~/.gitconfig "$BACKUP_DIR/"
cp ~/.npmrc "$BACKUP_DIR/"
cp ~/.eslintrc.json "$BACKUP_DIR/"
cp ~/.prettierrc "$BACKUP_DIR/"

# Export global package list
pnpm list -g > "$BACKUP_DIR/global-packages.txt"

# Backup custom scripts
cp -r ~/bin "$BACKUP_DIR/"

echo "Backup created at $BACKUP_DIR"
```

**Restore from backup:**
```bash
#!/bin/bash
BACKUP_DIR="$HOME/dev-setup-backup"

# Restore configuration files
cp "$BACKUP_DIR/.zshrc" ~/.zshrc
cp "$BACKUP_DIR/.gitconfig" ~/.gitconfig
cp "$BACKUP_DIR/.npmrc" ~/.npmrc

# Reinstall global packages
while IFS= read -r package; do
    pnpm add -g "$package"
done < "$BACKUP_DIR/global-packages.txt"
```

### Advanced Configuration

**Custom project scaffolding with Yeoman:**
```bash
# Install Yeoman
pnpm add -g yo

# Create custom generator
mkdir -p ~/.yeoman-generators/generator-mystack
cd ~/.yeoman-generators/generator-mystack
pnpm init -y
```

**Integration with Docker:**
```dockerfile
# Dockerfile template for Node.js projects
FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./
COPY pnpm-lock.yaml ./

# Install pnpm and dependencies
RUN npm install -g pnpm
RUN pnpm install --frozen-lockfile

# Copy source code
COPY . .

# Build application
RUN pnpm run build

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:3000/health || exit 1

# Start application
CMD ["pnpm", "start"]
```

This comprehensive setup will serve as your foundation for all Node.js development. The modular approach allows you to adapt and extend the configuration as your needs evolve, while maintaining consistency and efficiency across all projects.
"""
Legacy Script Migration System

Comprehensive migration system for converting existing startup.sh and package.sh
scripts to Elite Setup profiles with compatibility analysis and mapping.
"""

import re
import ast
from pathlib import Path
from typing import Dict, Any, List, Set, Optional, Tuple
import yaml
from dataclasses import dataclass, field

from machine_setup.core.exceptions import ConfigurationError
from machine_setup.config.profile_manager import ProfileManager


@dataclass
class ScriptAnalysis:
    """Analysis results from legacy script parsing."""
    
    script_path: Path
    script_type: str  # "startup", "package", "custom"
    detected_tools: List[str] = field(default_factory=list)
    detected_languages: List[str] = field(default_factory=list)
    shell_functions: List[str] = field(default_factory=list)
    configuration_files: List[str] = field(default_factory=list)
    environment_variables: Dict[str, str] = field(default_factory=dict)
    homebrew_packages: List[str] = field(default_factory=list)
    npm_packages: List[str] = field(default_factory=list)
    pip_packages: List[str] = field(default_factory=list)
    system_optimizations: Dict[str, Any] = field(default_factory=dict)
    complexity_score: int = 0
    estimated_modules: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "script_path": str(self.script_path),
            "script_type": self.script_type,
            "tools": self.detected_tools,
            "languages": self.detected_languages,
            "functions": self.shell_functions,
            "configs": self.configuration_files,
            "environment": self.environment_variables,
            "homebrew_packages": self.homebrew_packages,
            "npm_packages": self.npm_packages,
            "pip_packages": self.pip_packages,
            "optimizations": self.system_optimizations,
            "complexity": self._get_complexity_label(),
            "estimated_modules": self.estimated_modules,
        }
    
    def _get_complexity_label(self) -> str:
        """Get human-readable complexity label."""
        if self.complexity_score < 20:
            return "Simple"
        elif self.complexity_score < 50:
            return "Moderate"
        elif self.complexity_score < 100:
            return "Complex"
        else:
            return "Very Complex"
    
    def get(self, key: str, default=None):
        """Dictionary-like access to analysis data for CLI display compatibility."""
        analysis_dict = self.to_dict()
        return analysis_dict.get(key, default)
    
    def __getitem__(self, key):
        """Dictionary-like item access."""
        analysis_dict = self.to_dict()
        return analysis_dict[key]
    
    def __contains__(self, key):
        """Dictionary-like membership test."""
        analysis_dict = self.to_dict()
        return key in analysis_dict


@dataclass 
class MigrationResult:
    """Results from migrating a legacy script to Elite Setup profile."""
    
    success: bool
    profile_name: str
    profile_path: Optional[Path] = None
    mapped_modules: List[str] = field(default_factory=list)
    unmapped_features: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "success": self.success,
            "profile_name": self.profile_name,
            "profile_path": str(self.profile_path) if self.profile_path else None,
            "mapped_modules": self.mapped_modules,
            "unmapped_features": self.unmapped_features,
            "warnings": self.warnings,
            "errors": self.errors,
        }


class LegacyMigrator:
    """
    Comprehensive legacy script migration system.
    
    Analyzes existing shell scripts and converts them to Elite Setup profiles
    with intelligent feature mapping and compatibility preservation.
    """
    
    def __init__(self):
        self.profile_manager = ProfileManager()
        
        # Tool to module mapping
        self.tool_module_mapping = {
            # Programming languages
            "python3": "development.python",
            "node": "development.nodejs", 
            "go": "development.go",
            "rustc": "development.rust",
            "rust": "development.rust",
            "java": "development.java",
            "ruby": "development.ruby",
            "php": "development.php",
            
            # Infrastructure tools
            "docker": "infrastructure.docker",
            "docker-compose": "infrastructure.docker",
            "kubectl": "infrastructure.kubernetes",
            "helm": "infrastructure.kubernetes",
            "k9s": "infrastructure.kubernetes",
            "terraform": "infrastructure.terraform",
            "ansible": "infrastructure.terraform",
            
            # Cloud tools
            "aws": "infrastructure.cloud_tools",
            "awscli": "infrastructure.cloud_tools",
            "gcloud": "infrastructure.cloud_tools",
            "az": "infrastructure.cloud_tools",
            "azure-cli": "infrastructure.cloud_tools",
            
            # Databases
            "postgresql": "data.databases",
            "postgres": "data.databases",
            "mysql": "data.databases",
            "redis": "data.databases",
            "mongodb": "data.databases",
            "elasticsearch": "data.databases",
            
            # Security tools
            "nmap": "security.tools",
            "wireshark": "security.tools",
            "vault": "security.secrets",
            "gpg": "security.secrets",
            
            # Modern CLI
            "eza": "productivity.cli_tools",
            "bat": "productivity.cli_tools", 
            "fd": "productivity.cli_tools",
            "ripgrep": "productivity.cli_tools",
            "fzf": "productivity.cli_tools",
            "starship": "productivity.cli_tools",
            "jq": "productivity.cli_tools",
            
            # GUI applications
            "visual-studio-code": "productivity.gui_apps",
            "code": "productivity.gui_apps",
            "docker": "productivity.gui_apps",
            "postman": "productivity.gui_apps",
        }
        
        # Package manager patterns
        self.package_patterns = {
            "brew install": r"brew install\s+([^\\\n]+)",
            "brew install --cask": r"brew install --cask\s+([^\\\n]+)",
            "npm install -g": r"npm install -g\s+([^\\\n]+)",
            "pip3 install": r"pip3 install\s+([^\\\n]+)",
            "pip install": r"pip install\s+([^\\\n]+)",
        }
    
    def analyze_script(self, script_path: Path) -> ScriptAnalysis:
        """
        Analyze a legacy script and extract its components.
        
        Args:
            script_path: Path to the script to analyze
            
        Returns:
            ScriptAnalysis with detailed script breakdown
        """
        if not script_path.exists():
            raise ConfigurationError(f"Script not found: {script_path}")
        
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            raise ConfigurationError(f"Failed to read script: {str(e)}")
        
        analysis = ScriptAnalysis(
            script_path=script_path,
            script_type=self._detect_script_type(script_path, content)
        )
        
        # Analyze different aspects of the script
        self._analyze_package_installations(content, analysis)
        self._analyze_shell_functions(content, analysis)
        self._analyze_configuration_files(content, analysis)
        self._analyze_environment_variables(content, analysis)
        self._analyze_system_optimizations(content, analysis)
        self._calculate_complexity(analysis)
        self._estimate_required_modules(analysis)
        
        return analysis
    
    def migrate_to_profile(
        self,
        script_path: Path,
        profile_name: str,
        output_dir: Optional[Path] = None
    ) -> MigrationResult:
        """
        Migrate a legacy script to an Elite Setup profile.
        
        Args:
            script_path: Path to legacy script
            profile_name: Name for the new profile
            output_dir: Directory to save profile (optional)
            
        Returns:
            MigrationResult with migration details
        """
        try:
            # Analyze the script
            analysis = self.analyze_script(script_path)
            
            # Generate profile configuration
            profile_config = self._generate_profile_config(analysis, profile_name)
            
            # Save profile
            if output_dir:
                profile_path = output_dir / f"{profile_name}.yml"
            else:
                # Use default profile directory
                profile_dirs = self.profile_manager.profile_dirs
                profile_path = profile_dirs[0] / f"{profile_name}.yml" if profile_dirs else Path(f"{profile_name}.yml")
            
            profile_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(profile_path, 'w') as f:
                yaml.dump(profile_config, f, default_flow_style=False, indent=2)
            
            # Create migration result
            result = MigrationResult(
                success=True,
                profile_name=profile_name,
                profile_path=profile_path,
                mapped_modules=analysis.estimated_modules,
            )
            
            # Add warnings for features that couldn't be mapped
            self._add_migration_warnings(analysis, result)
            
            return result
            
        except Exception as e:
            return MigrationResult(
                success=False,
                profile_name=profile_name,
                errors=[f"Migration failed: {str(e)}"]
            )
    
    def interactive_migration(self):
        """Run interactive migration wizard."""
        from rich.console import Console
        from rich.prompt import Prompt, Confirm
        
        console = Console()
        
        console.print("🧙 [bold blue]Elite Setup Migration Wizard[/bold blue]")
        console.print("This wizard will help you migrate from legacy setup scripts.\n")
        
        # Find potential scripts
        potential_scripts = self._find_legacy_scripts()
        
        if not potential_scripts:
            console.print("[yellow]No legacy scripts found in common locations.[/yellow]")
            script_path = Prompt.ask("Enter path to your setup script")
            script_path = Path(script_path)
        else:
            console.print("Found potential setup scripts:")
            for i, script in enumerate(potential_scripts):
                console.print(f"  {i+1}. {script}")
            
            choice = Prompt.ask(
                "Select script to migrate",
                choices=[str(i+1) for i in range(len(potential_scripts))] + ["other"],
                default="1"
            )
            
            if choice == "other":
                script_path = Path(Prompt.ask("Enter path to your setup script"))
            else:
                script_path = potential_scripts[int(choice) - 1]
        
        # Analyze script
        console.print(f"\n🔍 Analyzing script: [cyan]{script_path}[/cyan]")
        analysis = self.analyze_script(script_path)
        
        # Display analysis
        console.print(f"📊 Found {len(analysis.detected_tools)} tools, {len(analysis.shell_functions)} functions")
        console.print(f"📈 Complexity: [yellow]{analysis._get_complexity_label()}[/yellow]")
        
        # Confirm migration
        if Confirm.ask("\nProceed with migration?", default=True):
            profile_name = Prompt.ask("Enter name for new profile", default=f"migrated-{script_path.stem}")
            
            result = self.migrate_to_profile(script_path, profile_name)
            
            if result.success:
                console.print(f"✅ [green]Migration successful![/green]")
                console.print(f"📁 Profile saved: [cyan]{result.profile_path}[/cyan]")
                console.print(f"🎯 You can now run: [bold]machine-setup setup --profile {profile_name}[/bold]")
            else:
                console.print(f"❌ [red]Migration failed:[/red]")
                for error in result.errors:
                    console.print(f"  • {error}")
    
    def _detect_script_type(self, script_path: Path, content: str) -> str:
        """Detect the type of script being analyzed."""
        filename = script_path.name.lower()
        
        if "startup" in filename:
            return "startup"
        elif "package" in filename or "analytics" in content.lower():
            return "package"
        elif "setup" in filename or "install" in filename:
            return "setup"
        else:
            return "custom"
    
    def _analyze_package_installations(self, content: str, analysis: ScriptAnalysis):
        """Analyze package installations in the script."""
        for package_manager, pattern in self.package_patterns.items():
            matches = re.findall(pattern, content, re.MULTILINE)
            
            for match in matches:
                packages = [pkg.strip() for pkg in match.split() if pkg.strip()]
                
                if "brew install" in package_manager:
                    analysis.homebrew_packages.extend(packages)
                elif "npm install" in package_manager:
                    analysis.npm_packages.extend(packages)
                elif "pip" in package_manager:
                    analysis.pip_packages.extend(packages)
                
                # Add to detected tools
                analysis.detected_tools.extend(packages)
        
        # Remove duplicates
        analysis.homebrew_packages = list(set(analysis.homebrew_packages))
        analysis.npm_packages = list(set(analysis.npm_packages))
        analysis.pip_packages = list(set(analysis.pip_packages))
        analysis.detected_tools = list(set(analysis.detected_tools))
    
    def _analyze_shell_functions(self, content: str, analysis: ScriptAnalysis):
        """Analyze shell functions defined in the script."""
        # Pattern for bash/zsh function definitions
        function_patterns = [
            r"^(\w+)\(\)\s*\{",  # function_name() {
            r"^function\s+(\w+)\s*\(\)\s*\{",  # function function_name() {
        ]
        
        for pattern in function_patterns:
            matches = re.findall(pattern, content, re.MULTILINE)
            analysis.shell_functions.extend(matches)
        
        # Remove duplicates and common shell builtins
        common_builtins = {"echo", "cd", "mkdir", "rm", "cp", "mv", "ls"}
        analysis.shell_functions = [
            func for func in set(analysis.shell_functions)
            if func not in common_builtins
        ]
    
    def _analyze_configuration_files(self, content: str, analysis: ScriptAnalysis):
        """Analyze configuration files created or modified."""
        # Look for file creation patterns
        file_patterns = [
            r"cat\s+>\s+([^\s]+)",  # cat > file
            r"echo\s+.*>\s+([^\s]+)",  # echo ... > file
            r"touch\s+([^\s]+)",  # touch file
            r"\.\w+rc",  # dotfiles like .bashrc, .zshrc
        ]
        
        config_files = set()
        
        for pattern in file_patterns:
            matches = re.findall(pattern, content)
            config_files.update(matches)
        
        # Look for common config file mentions
        common_configs = [".zshrc", ".bashrc", ".gitconfig", ".vimrc", ".tmux.conf"]
        for config in common_configs:
            if config in content:
                config_files.add(config)
        
        analysis.configuration_files = list(config_files)
    
    def _analyze_environment_variables(self, content: str, analysis: ScriptAnalysis):
        """Analyze environment variable settings."""
        # Pattern for export statements
        export_pattern = r"export\s+(\w+)=([^\n]+)"
        
        matches = re.findall(export_pattern, content)
        for var_name, var_value in matches:
            # Clean up the value (remove quotes, etc.)
            var_value = var_value.strip().strip('"\'')
            analysis.environment_variables[var_name] = var_value
    
    def _analyze_system_optimizations(self, content: str, analysis: ScriptAnalysis):
        """Analyze system optimization settings."""
        optimization_patterns = {
            "threads": r"(\w*THREADS?\w*)\s*=\s*(\d+)",
            "memory": r"(\w*MEMORY\w*)\s*=\s*([0-9]+[GM]B?)",
            "cpu": r"(\w*CPU\w*)\s*=\s*(\d+)",
        }
        
        for opt_type, pattern in optimization_patterns.items():
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                analysis.system_optimizations[opt_type] = dict(matches)
    
    def _calculate_complexity(self, analysis: ScriptAnalysis):
        """Calculate complexity score for the script."""
        score = 0
        
        # Base complexity factors
        score += len(analysis.detected_tools) * 2
        score += len(analysis.shell_functions) * 3
        score += len(analysis.configuration_files) * 2
        score += len(analysis.environment_variables) * 1
        score += len(analysis.homebrew_packages) * 1
        score += len(analysis.npm_packages) * 1
        score += len(analysis.pip_packages) * 1
        
        # Special complexity indicators
        if len(analysis.system_optimizations) > 0:
            score += 10  # System optimizations add complexity
        
        if len(analysis.shell_functions) > 10:
            score += 20  # Many functions indicate complex script
        
        analysis.complexity_score = score
    
    def _estimate_required_modules(self, analysis: ScriptAnalysis):
        """Estimate which Elite Setup modules would be needed."""
        estimated_modules = set()
        
        # Map detected tools to modules
        for tool in analysis.detected_tools:
            tool_lower = tool.lower()
            if tool_lower in self.tool_module_mapping:
                estimated_modules.add(self.tool_module_mapping[tool_lower])
        
        # Add base modules for macOS
        if analysis.homebrew_packages:
            estimated_modules.add("base.homebrew")
            estimated_modules.add("base.xcode_tools")
        
        # Infer modules from package types
        if analysis.npm_packages:
            estimated_modules.add("development.nodejs")
        
        if analysis.pip_packages:
            estimated_modules.add("development.python")
        
        # Add productivity modules if CLI tools detected
        cli_tools = {"eza", "bat", "fd", "ripgrep", "fzf", "starship"}
        if any(tool in analysis.detected_tools for tool in cli_tools):
            estimated_modules.add("productivity.cli_tools")
        
        # Add shell config if functions are defined
        if analysis.shell_functions:
            estimated_modules.add("productivity.shell_config")
        
        analysis.estimated_modules = sorted(list(estimated_modules))
    
    def _generate_profile_config(self, analysis: ScriptAnalysis, profile_name: str) -> Dict[str, Any]:
        """Generate Elite Setup profile configuration from analysis."""
        profile_config = {
            "profile": {
                "name": f"Migrated: {profile_name.replace('-', ' ').title()}",
                "description": f"Migrated from {analysis.script_path.name}",
                "version": "2.0.0",
                "target_percentile": 95,
            },
            
            "migration": {
                "source_script": str(analysis.script_path),
                "migration_date": "{{ ansible_date_time.iso8601 }}",
                "original_complexity": analysis._get_complexity_label(),
                "tools_migrated": len(analysis.detected_tools),
            },
            
            "modules": {},
        }
        
        # Add detected modules
        for module_name in analysis.estimated_modules:
            profile_config["modules"][module_name] = {"enabled": True}
        
        # Add specific package configurations
        if analysis.homebrew_packages:
            if "productivity.cli_tools" in profile_config["modules"]:
                profile_config["modules"]["productivity.cli_tools"]["tools"] = analysis.homebrew_packages[:10]
        
        if analysis.npm_packages:
            if "development.nodejs" in profile_config["modules"]:
                profile_config["modules"]["development.nodejs"]["global_packages"] = analysis.npm_packages
        
        if analysis.pip_packages:
            if "development.python" in profile_config["modules"]:
                profile_config["modules"]["development.python"]["packages"] = analysis.pip_packages
        
        # Add optimizations if detected
        if analysis.system_optimizations:
            profile_config["optimizations"] = {}
            
            if "threads" in analysis.system_optimizations:
                profile_config["optimizations"]["threading"] = analysis.system_optimizations["threads"]
            
            if "memory" in analysis.system_optimizations:
                profile_config["optimizations"]["memory"] = analysis.system_optimizations["memory"]
        
        # Add shell configuration if functions detected
        if analysis.shell_functions:
            profile_config["shell_config"] = {
                "functions": analysis.shell_functions,
                "migrated_from_script": True,
            }
        
        return profile_config
    
    def _add_migration_warnings(self, analysis: ScriptAnalysis, result: MigrationResult):
        """Add warnings for features that couldn't be automatically migrated."""
        
        # Check for custom shell functions
        if len(analysis.shell_functions) > 5:
            result.warnings.append(
                f"Script contains {len(analysis.shell_functions)} shell functions - "
                "manual review may be needed for complex functions"
            )
        
        # Check for system optimizations
        if analysis.system_optimizations:
            result.warnings.append(
                "System optimizations detected - verify they match your hardware"
            )
        
        # Check for configuration files
        if analysis.configuration_files:
            result.warnings.append(
                f"Script modifies {len(analysis.configuration_files)} config files - "
                "manual review recommended"
            )
        
        # Check for unmapped tools
        mapped_tools = set()
        for tool in analysis.detected_tools:
            if tool.lower() in self.tool_module_mapping:
                mapped_tools.add(tool)
        
        unmapped_tools = set(analysis.detected_tools) - mapped_tools
        if unmapped_tools:
            result.unmapped_features.extend(list(unmapped_tools))
            result.warnings.append(
                f"Some tools could not be automatically mapped: {', '.join(list(unmapped_tools)[:5])}"
            )
    
    def _find_legacy_scripts(self) -> List[Path]:
        """Find potential legacy setup scripts in common locations."""
        search_paths = [
            Path.cwd(),
            Path.home() / "scripts",
            Path.home() / "setup",
            Path.cwd().parent / "machine_setup",  # For Genesis repo structure
        ]
        
        script_patterns = ["*startup*", "*setup*", "*install*", "*package*", "*config*"]
        found_scripts = []
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
                
            for pattern in script_patterns:
                for script_path in search_path.glob(pattern):
                    if script_path.is_file() and script_path.suffix in [".sh", ".bash", ".zsh", ""]:
                        found_scripts.append(script_path)
        
        return found_scripts
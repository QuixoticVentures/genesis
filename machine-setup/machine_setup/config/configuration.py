"""
Configuration Management

Comprehensive configuration system with validation, templating, and
environment-specific settings management.
"""

import os
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, field
from pathlib import Path
import yaml
import json
from jinja2 import Template, Environment, FileSystemLoader

from machine_setup.core.platform_detector import SystemProfile
from machine_setup.core.exceptions import ConfigurationError


@dataclass
class ValidationResult:
    """Result of configuration validation."""
    
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "is_valid": self.is_valid,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class Configuration:
    """
    Comprehensive configuration management system.
    
    Handles profile loading, validation, templating, and environment-specific
    configuration for the Elite Setup system.
    """
    
    def __init__(
        self,
        profile_name: str,
        system_profile: SystemProfile,
        config_data: Dict[str, Any]
    ):
        """
        Initialize configuration.
        
        Args:
            profile_name: Name of the profile being used
            system_profile: Detected system characteristics
            config_data: Raw configuration data
        """
        self.profile_name = profile_name
        self.system_profile = system_profile
        self.config_data = config_data.copy()
        
        # Process templates and environment variables
        self._process_templates()
        self._expand_environment_variables()
    
    def validate(self) -> ValidationResult:
        """
        Validate the configuration.
        
        Returns:
            ValidationResult with validation status and any errors/warnings
        """
        errors = []
        warnings = []
        
        # Check required sections
        required_sections = ["profile", "modules"]
        for section in required_sections:
            if section not in self.config_data:
                errors.append(f"Missing required section: {section}")
        
        # Validate profile section
        if "profile" in self.config_data:
            profile_errors, profile_warnings = self._validate_profile_section()
            errors.extend(profile_errors)
            warnings.extend(profile_warnings)
        
        # Validate modules section
        if "modules" in self.config_data:
            module_errors, module_warnings = self._validate_modules_section()
            errors.extend(module_errors)
            warnings.extend(module_warnings)
        
        # Validate system requirements
        if "system_requirements" in self.config_data:
            req_errors, req_warnings = self._validate_system_requirements()
            errors.extend(req_errors)
            warnings.extend(req_warnings)
        
        # Validate optimizations
        if "optimizations" in self.config_data:
            opt_errors, opt_warnings = self._validate_optimizations()
            errors.extend(opt_errors)
            warnings.extend(opt_warnings)
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    def get_enabled_modules(self) -> List[str]:
        """Get list of enabled modules for this configuration."""
        modules = []
        
        if "modules" in self.config_data:
            modules_config = self.config_data["modules"]
            
            if isinstance(modules_config, list):
                # Simple list of module names
                modules = [str(module) for module in modules_config]
            elif isinstance(modules_config, dict):
                # Dictionary with module configurations
                for module_name, module_config in modules_config.items():
                    if isinstance(module_config, dict):
                        if module_config.get("enabled", True):
                            modules.append(str(module_name))
                    else:
                        # Assume enabled if not explicitly disabled
                        modules.append(str(module_name))
        
        return modules
    
    def get_module_config(self, module_name: str) -> Dict[str, Any]:
        """Get configuration for a specific module."""
        if "modules" not in self.config_data:
            return {}
        
        modules_config = self.config_data["modules"]
        
        if isinstance(modules_config, dict) and module_name in modules_config:
            module_config = modules_config[module_name]
            if isinstance(module_config, dict):
                return module_config.copy()
        
        return {}
    
    def get_optimization_setting(self, category: str, setting: str, default: Any = None) -> Any:
        """Get a specific optimization setting."""
        if "optimizations" not in self.config_data:
            return default
        
        optimizations = self.config_data["optimizations"]
        
        if category in optimizations and setting in optimizations[category]:
            return optimizations[category][setting]
        
        return default
    
    def get_setting(self, path: str, default: Any = None) -> Any:
        """
        Get a configuration setting using dot notation.
        
        Args:
            path: Dot-separated path to setting (e.g., "profile.version")
            default: Default value if setting not found
            
        Returns:
            Configuration value or default
        """
        keys = path.split(".")
        current = self.config_data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
        
        return current
    
    def set_setting(self, path: str, value: Any) -> None:
        """
        Set a configuration setting using dot notation.
        
        Args:
            path: Dot-separated path to setting
            value: Value to set
        """
        keys = path.split(".")
        current = self.config_data
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def merge_config(self, other_config: Dict[str, Any]) -> None:
        """
        Merge another configuration into this one.
        
        Args:
            other_config: Configuration data to merge
        """
        self.config_data = self._deep_merge(self.config_data, other_config)
    
    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as dictionary."""
        return self.config_data.copy()
    
    def get_system_requirements(self) -> Dict[str, Any]:
        """Get system requirements from profile configuration."""
        return self.config_data.get('system_requirements', {})
    
    def save_to_file(self, file_path: Path, format: str = "yaml") -> None:
        """
        Save configuration to file.
        
        Args:
            file_path: Path to save configuration
            format: File format ("yaml" or "json")
        """
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format.lower() == "yaml":
                with open(file_path, 'w') as f:
                    yaml.dump(self.config_data, f, default_flow_style=False, indent=2)
            elif format.lower() == "json":
                with open(file_path, 'w') as f:
                    json.dump(self.config_data, f, indent=2)
            else:
                raise ConfigurationError(f"Unsupported format: {format}")
                
        except Exception as e:
            raise ConfigurationError(f"Failed to save configuration: {str(e)}")
    
    def _process_templates(self) -> None:
        """Process Jinja2 templates in configuration values."""
        template_context = {
            "system": {
                "os_name": self.system_profile.os_name,
                "os_version": self.system_profile.os_version,
                "architecture": self.system_profile.architecture,
                "cpu_cores": self.system_profile.cpu_cores,
                "memory_gb": self.system_profile.memory_total_gb,
                "optimal_threads": self.system_profile.optimal_threads,
                "system_tier": self.system_profile.system_tier,
                "package_manager": self.system_profile.package_manager,
                "shell": self.system_profile.shell,
            },
            "profile": {
                "name": self.profile_name,
            },
            "env": dict(os.environ),
        }
        
        self.config_data = self._process_templates_recursive(
            self.config_data, 
            template_context
        )
    
    def _process_templates_recursive(
        self, 
        obj: Any, 
        context: Dict[str, Any]
    ) -> Any:
        """Recursively process templates in configuration object."""
        if isinstance(obj, dict):
            return {
                key: self._process_templates_recursive(value, context)
                for key, value in obj.items()
            }
        elif isinstance(obj, list):
            return [
                self._process_templates_recursive(item, context)
                for item in obj
            ]
        elif isinstance(obj, str):
            try:
                template = Template(obj)
                return template.render(**context)
            except Exception:
                # If template processing fails, return original string
                return obj
        else:
            return obj
    
    def _expand_environment_variables(self) -> None:
        """Expand environment variables in configuration values."""
        self.config_data = self._expand_env_vars_recursive(self.config_data)
    
    def _expand_env_vars_recursive(self, obj: Any) -> Any:
        """Recursively expand environment variables in configuration object."""
        if isinstance(obj, dict):
            return {
                key: self._expand_env_vars_recursive(value)
                for key, value in obj.items()
            }
        elif isinstance(obj, list):
            return [
                self._expand_env_vars_recursive(item)
                for item in obj
            ]
        elif isinstance(obj, str):
            return os.path.expandvars(obj)
        else:
            return obj
    
    def _validate_profile_section(self) -> tuple[List[str], List[str]]:
        """Validate the profile section of configuration."""
        errors = []
        warnings = []
        
        profile = self.config_data["profile"]
        
        # Check required fields
        required_fields = ["name"]
        for field in required_fields:
            if field not in profile:
                errors.append(f"Profile missing required field: {field}")
        
        # Validate version if present
        if "version" in profile:
            version = str(profile["version"])
            if not re.match(r"^\d+\.\d+\.\d+", version):
                warnings.append(f"Profile version format may be invalid: {version}")
        
        # Validate target percentile
        if "target_percentile" in profile:
            percentile = profile["target_percentile"]
            if not isinstance(percentile, (int, float)) or percentile < 50 or percentile > 100:
                errors.append("Profile target_percentile must be between 50 and 100")
        
        return errors, warnings
    
    def _validate_modules_section(self) -> tuple[List[str], List[str]]:
        """Validate the modules section of configuration."""
        errors = []
        warnings = []
        
        modules = self.config_data["modules"]
        
        if isinstance(modules, list):
            # Validate module names
            for module in modules:
                if not isinstance(module, str) or not module:
                    errors.append(f"Invalid module name: {module}")
                elif not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*(\.[a-zA-Z_][a-zA-Z0-9_]*)*$", module):
                    warnings.append(f"Module name may be invalid: {module}")
                    
        elif isinstance(modules, dict):
            # Validate module configurations
            for module_name, module_config in modules.items():
                if not isinstance(module_name, str) or not module_name:
                    errors.append(f"Invalid module name: {module_name}")
                
                if isinstance(module_config, dict):
                    # Validate module configuration
                    if "enabled" in module_config:
                        if not isinstance(module_config["enabled"], bool):
                            errors.append(f"Module {module_name} 'enabled' must be boolean")
                    
                    if "version" in module_config:
                        version = str(module_config["version"])
                        if not re.match(r"^[\d\.\-\w]+$", version):
                            warnings.append(f"Module {module_name} version format may be invalid: {version}")
        else:
            errors.append("Modules section must be list or dictionary")
        
        return errors, warnings
    
    def _validate_system_requirements(self) -> tuple[List[str], List[str]]:
        """Validate system requirements section."""
        errors = []
        warnings = []
        
        requirements = self.config_data["system_requirements"]
        
        # Validate memory requirements
        if "minimum_ram" in requirements:
            min_ram = requirements["minimum_ram"]
            if isinstance(min_ram, str):
                # Parse RAM specification (e.g., "16GB")
                ram_match = re.match(r"^(\d+(?:\.\d+)?)([GM]B)$", min_ram.upper())
                if ram_match:
                    value, unit = ram_match.groups()
                    ram_gb = float(value) * (1 if unit == "GB" else 0.001)
                    if ram_gb > self.system_profile.memory_total_gb:
                        warnings.append(f"System has {self.system_profile.memory_total_gb}GB RAM, but {min_ram} required")
                else:
                    errors.append(f"Invalid RAM specification: {min_ram}")
        
        # Validate CPU requirements
        if "cpu_cores" in requirements:
            required_cores = requirements["cpu_cores"]
            if isinstance(required_cores, int):
                if required_cores > self.system_profile.cpu_cores:
                    warnings.append(f"System has {self.system_profile.cpu_cores} cores, but {required_cores} required")
        
        return errors, warnings
    
    def _validate_optimizations(self) -> tuple[List[str], List[str]]:
        """Validate optimizations section."""
        errors = []
        warnings = []
        
        optimizations = self.config_data["optimizations"]
        
        # Validate threading settings
        if "threading" in optimizations:
            threading = optimizations["threading"]
            for key, value in threading.items():
                if key.endswith("_threads") and isinstance(value, int):
                    if value > self.system_profile.cpu_threads:
                        warnings.append(f"Threading setting {key}={value} exceeds available threads ({self.system_profile.cpu_threads})")
                elif key.endswith("_threads") and value == "auto":
                    # Auto is valid
                    pass
                else:
                    warnings.append(f"Unknown threading optimization: {key}")
        
        # Validate memory settings
        if "memory" in optimizations:
            memory = optimizations["memory"]
            for key, value in memory.items():
                if isinstance(value, str) and re.match(r"^\d+(\.\d+)?[GM]B$", value.upper()):
                    # Valid memory specification
                    pass
                else:
                    warnings.append(f"Invalid memory specification: {key}={value}")
        
        return errors, warnings
    
    def _deep_merge(self, dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries."""
        result = dict1.copy()
        
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result


import re
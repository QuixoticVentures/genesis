"""
Profile Manager

Comprehensive profile management system for loading, validating, and managing
setup profiles with inheritance, templating, and environment-specific overrides.
"""

import yaml
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
# Replace deprecated pkg_resources with importlib.resources
try:
    from importlib.resources import files, as_file
    HAS_IMPORTLIB_RESOURCES = True
except ImportError:
    # Fallback for Python < 3.9
    try:
        from importlib_resources import files, as_file
        HAS_IMPORTLIB_RESOURCES = True
    except ImportError:
        import pkg_resources
        HAS_IMPORTLIB_RESOURCES = False

from machine_setup.core.exceptions import ConfigurationError


class ProfileManager:
    """
    Comprehensive profile management system.
    
    Handles loading profiles from multiple sources, profile inheritance,
    environment-specific overrides, and profile validation.
    """
    
    def __init__(self, profile_dirs: Optional[List[Path]] = None):
        """
        Initialize profile manager.
        
        Args:
            profile_dirs: Additional directories to search for profiles
        """
        self.profile_dirs = profile_dirs or []
        
        # Add default profile directories
        self._add_default_profile_dirs()
        
        # Cache for loaded profiles
        self._profile_cache: Dict[str, Dict[str, Any]] = {}
    
    def load_profile(self, profile_name: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Load a profile by name.
        
        Args:
            profile_name: Name of the profile to load
            use_cache: Whether to use cached profiles
            
        Returns:
            Profile configuration dictionary
            
        Raises:
            ConfigurationError: If profile cannot be found or loaded
        """
        if use_cache and profile_name in self._profile_cache:
            return self._profile_cache[profile_name].copy()
        
        profile_data = self._find_and_load_profile(profile_name)
        
        # Process inheritance
        if "inherits" in profile_data:
            profile_data = self._process_inheritance(profile_data)
        
        # Process includes
        if "includes" in profile_data:
            profile_data = self._process_includes(profile_data)
        
        # Validate profile structure
        self._validate_profile_structure(profile_data, profile_name)
        
        # Cache the processed profile
        if use_cache:
            self._profile_cache[profile_name] = profile_data.copy()
        
        return profile_data
    
    def list_available_profiles(self) -> List[str]:
        """
        List all available profiles.
        
        Returns:
            List of profile names
        """
        profiles = set()
        
        for profile_dir in self.profile_dirs:
            if not profile_dir.exists():
                continue
            
            # Find YAML and JSON profile files
            for pattern in ["*.yml", "*.yaml", "*.json"]:
                for profile_file in profile_dir.glob(pattern):
                    # Extract profile name (filename without extension)
                    profile_name = profile_file.stem
                    profiles.add(profile_name)
        
        return sorted(list(profiles))
    
    def create_profile(
        self,
        profile_name: str,
        profile_data: Dict[str, Any],
        profile_dir: Optional[Path] = None,
        format: str = "yaml"
    ) -> None:
        """
        Create a new profile.
        
        Args:
            profile_name: Name of the profile
            profile_data: Profile configuration data
            profile_dir: Directory to save profile (uses first profile dir if None)
            format: File format ("yaml" or "json")
        """
        if profile_dir is None:
            profile_dir = self.profile_dirs[0] if self.profile_dirs else Path.cwd()
        
        profile_dir.mkdir(parents=True, exist_ok=True)
        
        # Determine file extension
        ext = "yml" if format.lower() == "yaml" else "json"
        profile_file = profile_dir / f"{profile_name}.{ext}"
        
        try:
            with open(profile_file, 'w') as f:
                if format.lower() == "yaml":
                    yaml.dump(profile_data, f, default_flow_style=False, indent=2)
                else:
                    json.dump(profile_data, f, indent=2)
                    
            # Invalidate cache
            if profile_name in self._profile_cache:
                del self._profile_cache[profile_name]
                
        except Exception as e:
            raise ConfigurationError(f"Failed to create profile {profile_name}: {str(e)}")
    
    def get_profile_info(self, profile_name: str) -> Dict[str, Any]:
        """
        Get information about a profile with accurate module counts matching execution.
        
        Args:
            profile_name: Name of the profile
            
        Returns:
            Profile metadata and accurate module information
        """
        profile_data = self.load_profile(profile_name)
        
        # CRITICAL FIX: Use same counting logic as execution engine
        # Create temporary system profile and configuration for accurate module resolution
        try:
            from machine_setup.core.platform_detector import PlatformDetector
            from machine_setup.config.configuration import Configuration
            from machine_setup.core.dependency_resolver import DependencyResolver
            
            # Create system profile for accurate module resolution
            platform_detector = PlatformDetector()
            system_profile = platform_detector.analyze_system()
            
            # Create configuration and resolve dependencies (same as orchestrator)
            config = Configuration(profile_name, system_profile, profile_data)
            enabled_modules = config.get_enabled_modules()
            
            dependency_resolver = DependencyResolver()
            resolved_modules = dependency_resolver.resolve_dependencies(enabled_modules, system_profile)
            
            # Use resolved module count (matches execution)
            actual_module_count = len(resolved_modules)
            
            return {
                "name": profile_name,
                "description": profile_data.get("profile", {}).get("description", ""),
                "version": profile_data.get("profile", {}).get("version", "1.0.0"),
                "target_percentile": profile_data.get("profile", {}).get("target_percentile", 95),
                "modules": actual_module_count,  # ACCURATE COUNT matching execution
                "enabled_modules": resolved_modules,  # DETAILED BREAKDOWN for debugging
                "inherits": profile_data.get("inherits"),
                "includes": profile_data.get("includes", []),
                "system_requirements": profile_data.get("system_requirements", {}),
            }
            
        except Exception as e:
            # Fallback to original counting if resolution fails
            return {
                "name": profile_name,
                "description": profile_data.get("profile", {}).get("description", ""),
                "version": profile_data.get("profile", {}).get("version", "1.0.0"),
                "target_percentile": profile_data.get("profile", {}).get("target_percentile", 95),
                "modules": len(self._get_modules_list(profile_data)),
                "inherits": profile_data.get("inherits"),
                "includes": profile_data.get("includes", []),
                "system_requirements": profile_data.get("system_requirements", {}),
                "resolution_error": str(e),  # Debug info
            }
    
    def validate_profile(self, profile_name: str) -> Dict[str, Any]:
        """
        Validate a profile and return validation results.
        
        Args:
            profile_name: Name of the profile to validate
            
        Returns:
            Validation results dictionary
        """
        try:
            profile_data = self.load_profile(profile_name)
            self._validate_profile_structure(profile_data, profile_name)
            
            return {
                "valid": True,
                "errors": [],
                "warnings": [],
                "profile_name": profile_name,
            }
            
        except Exception as e:
            return {
                "valid": False,
                "errors": [str(e)],
                "warnings": [],
                "profile_name": profile_name,
            }
    
    def _add_default_profile_dirs(self) -> None:
        """Add default directories to search for profiles."""
        # Package profiles directory
        try:
            if HAS_IMPORTLIB_RESOURCES:
                # Use modern importlib.resources - but avoid temp path issues
                # Just use fallback approach for profiles since they need persistent paths
                package_profiles = Path(__file__).parent / "profiles"
                if package_profiles.exists():
                    self.profile_dirs.append(package_profiles)
            else:
                # Fallback to deprecated pkg_resources
                package_profiles = Path(pkg_resources.resource_filename(
                    'machine_setup', 'config/profiles'
                ))
                if package_profiles.exists():
                    self.profile_dirs.append(package_profiles)
        except Exception:
            # Final fallback to relative path
            package_profiles = Path(__file__).parent / "profiles"
            if package_profiles.exists():
                self.profile_dirs.append(package_profiles)
        
        # User profiles directory
        user_config_dir = Path.home() / ".config" / "machine-setup" / "profiles"
        self.profile_dirs.append(user_config_dir)
        
        # System profiles directory  
        system_config_dir = Path("/etc/machine-setup/profiles")
        if system_config_dir.exists():
            self.profile_dirs.append(system_config_dir)
    
    def _find_and_load_profile(self, profile_name: str) -> Dict[str, Any]:
        """Find and load a profile file."""
        for profile_dir in self.profile_dirs:
            if not profile_dir.exists():
                continue
            
            # Try different file extensions
            for ext in ["yml", "yaml", "json"]:
                profile_file = profile_dir / f"{profile_name}.{ext}"
                if profile_file.exists():
                    return self._load_profile_file(profile_file)
        
        raise ConfigurationError(f"Profile '{profile_name}' not found in any profile directory")
    
    def _load_profile_file(self, profile_file: Path) -> Dict[str, Any]:
        """Load a single profile file."""
        try:
            with open(profile_file, 'r') as f:
                if profile_file.suffix.lower() in ['.yml', '.yaml']:
                    return yaml.safe_load(f) or {}
                elif profile_file.suffix.lower() == '.json':
                    return json.load(f) or {}
                else:
                    raise ConfigurationError(f"Unsupported profile file format: {profile_file.suffix}")
                    
        except yaml.YAMLError as e:
            raise ConfigurationError(f"Invalid YAML in profile {profile_file}: {str(e)}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in profile {profile_file}: {str(e)}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load profile {profile_file}: {str(e)}")
    
    def _process_inheritance(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process profile inheritance."""
        inherits_from = profile_data.get("inherits")
        if not inherits_from:
            return profile_data
        
        if isinstance(inherits_from, str):
            inherits_from = [inherits_from]
        
        # Load parent profiles and merge
        merged_data = {}
        for parent_profile in inherits_from:
            parent_data = self.load_profile(parent_profile)
            merged_data = self._deep_merge(merged_data, parent_data)
        
        # Merge current profile over parent data
        result = self._deep_merge(merged_data, profile_data)
        
        # Remove inherits key from final result
        if "inherits" in result:
            del result["inherits"]
        
        return result
    
    def _process_includes(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process profile includes."""
        includes = profile_data.get("includes", [])
        if not includes:
            return profile_data
        
        result = profile_data.copy()
        
        for include_spec in includes:
            if isinstance(include_spec, str):
                # Simple include - merge entire profile
                include_data = self.load_profile(include_spec)
                result = self._deep_merge(result, include_data)
            elif isinstance(include_spec, dict):
                # Selective include
                include_profile = include_spec.get("profile")
                include_sections = include_spec.get("sections", [])
                
                if include_profile:
                    include_data = self.load_profile(include_profile)
                    
                    if include_sections:
                        # Only include specified sections
                        for section in include_sections:
                            if section in include_data:
                                if section not in result:
                                    result[section] = {}
                                if isinstance(result[section], dict) and isinstance(include_data[section], dict):
                                    result[section] = self._deep_merge(result[section], include_data[section])
                                else:
                                    result[section] = include_data[section]
                    else:
                        # Include entire profile
                        result = self._deep_merge(result, include_data)
        
        # Remove includes key from final result
        if "includes" in result:
            del result["includes"]
        
        return result
    
    def _validate_profile_structure(self, profile_data: Dict[str, Any], profile_name: str) -> None:
        """Validate the structure of a profile."""
        # Check required top-level sections
        required_sections = ["profile"]
        for section in required_sections:
            if section not in profile_data:
                raise ConfigurationError(f"Profile '{profile_name}' missing required section: {section}")
        
        # Validate profile section
        profile_section = profile_data["profile"]
        if not isinstance(profile_section, dict):
            raise ConfigurationError(f"Profile '{profile_name}' profile section must be a dictionary")
        
        # Check required profile fields
        required_profile_fields = ["name"]
        for field in required_profile_fields:
            if field not in profile_section:
                raise ConfigurationError(f"Profile '{profile_name}' missing required field in profile section: {field}")
        
        # Validate modules section if present
        if "modules" in profile_data:
            modules = profile_data["modules"]
            if not isinstance(modules, (list, dict)):
                raise ConfigurationError(f"Profile '{profile_name}' modules section must be list or dictionary")
        
        # Validate system requirements if present
        if "system_requirements" in profile_data:
            sys_req = profile_data["system_requirements"]
            if not isinstance(sys_req, dict):
                raise ConfigurationError(f"Profile '{profile_name}' system_requirements must be dictionary")
    
    def _get_modules_list(self, profile_data: Dict[str, Any]) -> List[str]:
        """Extract list of modules from profile data."""
        modules = []
        
        if "modules" in profile_data:
            modules_config = profile_data["modules"]
            
            if isinstance(modules_config, list):
                modules = [str(module) for module in modules_config]
            elif isinstance(modules_config, dict):
                for module_name, module_config in modules_config.items():
                    if isinstance(module_config, dict):
                        if module_config.get("enabled", True):
                            modules.append(str(module_name))
                    else:
                        modules.append(str(module_name))
        
        return modules
    
    def _deep_merge(self, dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries."""
        result = dict1.copy()
        
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            elif key in result and isinstance(result[key], list) and isinstance(value, list):
                # For lists, extend rather than replace
                result[key] = result[key] + value
            else:
                result[key] = value
        
        return result
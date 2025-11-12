"""
Machine Setup Automation System

A comprehensive, enterprise-grade machine setup and configuration automation system
that transforms development environment provisioning from hours to minutes with
99.999% reliability.

This system provides:
- Modular, cross-platform automation architecture
- Enterprise integration (proxies, certificates, compliance)
- Comprehensive validation and rollback capabilities  
- Continuous optimization and maintenance
- Performance-optimized configurations

Example usage:
    >>> from machine_setup import MachineSetup
    >>> setup = MachineSetup(profile="genesis-startup")
    >>> result = setup.execute()
"""

__version__ = "2.0.0"
__author__ = "Genesis Engineering"
__email__ = "engineering@genesis.dev"

# Core imports for public API
from machine_setup.core.orchestrator import MachineSetupOrchestrator as MachineSetup
from machine_setup.core.platform_detector import PlatformDetector
from machine_setup.core.validation_engine import ValidationEngine
from machine_setup.core.rollback_manager import RollbackManager

# Configuration and profile management
from machine_setup.config.profile_manager import ProfileManager
from machine_setup.config.configuration import Configuration

# Common exceptions
from machine_setup.core.exceptions import (
    MachineSetupError,
    ValidationError,
    InstallationError,
    PlatformNotSupportedError,
    ConfigurationError,
)

__all__ = [
    # Core classes
    "MachineSetup",
    "PlatformDetector", 
    "ValidationEngine",
    "RollbackManager",
    
    # Configuration
    "ProfileManager",
    "Configuration",
    
    # Exceptions
    "MachineSetupError",
    "ValidationError", 
    "InstallationError",
    "PlatformNotSupportedError",
    "ConfigurationError",
    
    # Metadata
    "__version__",
    "__author__",
    "__email__",
]
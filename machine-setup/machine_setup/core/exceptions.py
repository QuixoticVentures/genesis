"""
Machine Setup Exception Classes

Comprehensive exception hierarchy for the Machine Setup system.
All exceptions include detailed context and recovery suggestions.
"""

from typing import Optional, Dict, Any, List
import traceback


class MachineSetupError(Exception):
    """Base exception for all Machine Setup errors."""
    
    def __init__(
        self, 
        message: str, 
        error_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        self.message = message
        self.error_code = error_code or "MACHINE_SETUP_ERROR"
        self.context = context or {}
        self.recovery_suggestions = recovery_suggestions or []
        self.traceback_info = traceback.format_exc()
        
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for logging and reporting."""
        return {
            "error_type": self.__class__.__name__,
            "error_code": self.error_code,
            "message": self.message,
            "context": self.context,
            "recovery_suggestions": self.recovery_suggestions,
            "traceback": self.traceback_info,
        }


class ValidationError(MachineSetupError):
    """Raised when system validation fails."""
    
    def __init__(self, message: str, validation_type: str, **kwargs):
        self.validation_type = validation_type
        super().__init__(
            message,
            error_code="VALIDATION_FAILED",
            **kwargs
        )


class InstallationError(MachineSetupError):
    """Raised when module installation fails."""
    
    def __init__(self, message: str, module_name: str, **kwargs):
        self.module_name = module_name
        super().__init__(
            message,
            error_code="INSTALLATION_FAILED",
            **kwargs
        )


class PlatformNotSupportedError(MachineSetupError):
    """Raised when the current platform is not supported."""
    
    def __init__(self, platform: str, **kwargs):
        self.platform = platform
        super().__init__(
            f"Platform '{platform}' is not supported",
            error_code="PLATFORM_NOT_SUPPORTED",
            recovery_suggestions=[
                "Check system requirements in documentation",
                "Contact support for platform-specific guidance",
                "Consider using supported platform alternatives"
            ],
            **kwargs
        )


class ConfigurationError(MachineSetupError):
    """Raised when configuration is invalid or missing."""
    
    def __init__(self, message: str, config_path: Optional[str] = None, **kwargs):
        self.config_path = config_path
        super().__init__(
            message,
            error_code="CONFIGURATION_ERROR",
            **kwargs
        )


class DependencyError(MachineSetupError):
    """Raised when dependency resolution fails."""
    
    def __init__(self, message: str, dependency: str, **kwargs):
        self.dependency = dependency
        super().__init__(
            message,
            error_code="DEPENDENCY_ERROR",
            **kwargs
        )


class NetworkError(MachineSetupError):
    """Raised when network operations fail."""
    
    def __init__(self, message: str, url: Optional[str] = None, **kwargs):
        self.url = url
        super().__init__(
            message,
            error_code="NETWORK_ERROR",
            recovery_suggestions=[
                "Check internet connection",
                "Verify proxy settings if behind corporate firewall",
                "Try again after network issues are resolved"
            ],
            **kwargs
        )


class SecurityError(MachineSetupError):
    """Raised when security validation fails."""
    
    def __init__(self, message: str, security_check: str, **kwargs):
        self.security_check = security_check
        super().__init__(
            message,
            error_code="SECURITY_ERROR",
            **kwargs
        )


class RollbackError(MachineSetupError):
    """Raised when rollback operations fail."""
    
    def __init__(self, message: str, rollback_point: Optional[str] = None, **kwargs):
        self.rollback_point = rollback_point
        super().__init__(
            message,
            error_code="ROLLBACK_ERROR",
            recovery_suggestions=[
                "Manual system recovery may be required",
                "Check system logs for detailed error information",
                "Contact support with rollback error details"
            ],
            **kwargs
        )


class EnterpriseError(MachineSetupError):
    """Raised when enterprise features fail."""
    
    def __init__(self, message: str, enterprise_feature: str, **kwargs):
        self.enterprise_feature = enterprise_feature
        super().__init__(
            message,
            error_code="ENTERPRISE_ERROR",
            **kwargs
        )


class PermissionError(MachineSetupError):
    """Raised when insufficient permissions prevent operations."""
    
    def __init__(self, message: str, required_permission: str, **kwargs):
        self.required_permission = required_permission
        super().__init__(
            message,
            error_code="PERMISSION_ERROR",
            recovery_suggestions=[
                f"Ensure you have {required_permission} permissions",
                "Run with elevated privileges if required",
                "Contact system administrator for permission assistance"
            ],
            **kwargs
        )


class TimeoutError(MachineSetupError):
    """Raised when operations exceed timeout limits."""
    
    def __init__(self, message: str, timeout_seconds: int, **kwargs):
        self.timeout_seconds = timeout_seconds
        super().__init__(
            message,
            error_code="TIMEOUT_ERROR",
            recovery_suggestions=[
                f"Operation timed out after {timeout_seconds} seconds",
                "Check system performance and network connectivity",
                "Consider increasing timeout limits for slow systems"
            ],
            **kwargs
        )
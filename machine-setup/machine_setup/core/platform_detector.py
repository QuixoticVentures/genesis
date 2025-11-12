"""
Platform Detection and System Profiling

Comprehensive system analysis including hardware capabilities, OS detection,
network environment analysis, and performance optimization parameter calculation.
"""

import platform
import subprocess
import sys
import os
import psutil
import socket
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import distro  # For Linux distribution detection

from machine_setup.core.exceptions import PlatformNotSupportedError, ValidationError


@dataclass
class SystemProfile:
    """Complete system profile with all detected characteristics."""
    
    # Basic platform info
    os_name: str
    os_version: str
    architecture: str
    platform_system: str
    
    # Hardware specs
    cpu_brand: str
    cpu_cores: int
    cpu_threads: int
    memory_total_gb: float
    disk_total_gb: float
    disk_free_gb: float
    
    # Performance optimization parameters
    optimal_threads: int
    container_cpu: int
    container_memory_gb: int
    database_shared_buffers: str
    database_cache_size: str
    
    # Network environment
    has_internet: bool
    behind_proxy: bool
    proxy_config: Optional[Dict[str, str]]
    
    # Environment characteristics
    is_corporate: bool
    is_virtualized: bool
    package_manager: str
    shell: str
    
    # System tier classification
    system_tier: str  # "entry", "mid-range", "high-end", "workstation"
    performance_class: str  # "basic", "standard", "premium", "elite"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return asdict(self)


class PlatformDetector:
    """
    Comprehensive platform detection and system profiling.
    
    Analyzes system capabilities and generates optimized configuration parameters
    for maximum performance across different hardware and software configurations.
    """
    
    def __init__(self):
        self._cache: Optional[SystemProfile] = None
        self.supported_platforms = {
            "Darwin": ["macOS"],
            "Linux": ["Ubuntu", "CentOS", "Fedora", "Debian", "Arch", "RHEL", "SUSE"],
            "Windows": ["Windows 10", "Windows 11", "Windows Server"]
        }
    
    def analyze_system(self, force_refresh: bool = False) -> SystemProfile:
        """
        Perform comprehensive system analysis and return complete profile.
        
        Args:
            force_refresh: Force re-analysis even if cached profile exists
            
        Returns:
            SystemProfile with all detected system characteristics
            
        Raises:
            PlatformNotSupportedError: If platform is not supported
            ValidationError: If system analysis fails
        """
        if self._cache and not force_refresh:
            return self._cache
        
        try:
            profile = SystemProfile(
                # Basic platform detection
                os_name=self._detect_os_name(),
                os_version=self._detect_os_version(),
                architecture=platform.machine(),
                platform_system=platform.system(),
                
                # Hardware analysis
                cpu_brand=self._detect_cpu_brand(),
                cpu_cores=self._detect_cpu_cores(),
                cpu_threads=self._detect_cpu_threads(),
                memory_total_gb=self._detect_memory_gb(),
                disk_total_gb=self._detect_disk_total_gb(),
                disk_free_gb=self._detect_disk_free_gb(),
                
                # Performance optimization
                optimal_threads=0,  # Will be calculated
                container_cpu=0,    # Will be calculated
                container_memory_gb=0,  # Will be calculated
                database_shared_buffers="",  # Will be calculated
                database_cache_size="",      # Will be calculated
                
                # Network environment
                has_internet=self._check_internet_connectivity(),
                behind_proxy=self._detect_proxy(),
                proxy_config=self._get_proxy_config(),
                
                # Environment characteristics
                is_corporate=self._detect_corporate_environment(),
                is_virtualized=self._detect_virtualization(),
                package_manager=self._detect_package_manager(),
                shell=self._detect_shell(),
                
                # Classification
                system_tier="",      # Will be calculated
                performance_class="", # Will be calculated
            )
            
            # Calculate derived values
            self._calculate_optimization_parameters(profile)
            self._classify_system_tier(profile)
            self._validate_platform_support(profile)
            
            self._cache = profile
            return profile
            
        except Exception as e:
            raise ValidationError(
                f"Failed to analyze system: {str(e)}",
                validation_type="system_analysis",
                context={"error": str(e)}
            )
    
    def _detect_os_name(self) -> str:
        """Detect specific OS name and distribution."""
        system = platform.system()
        
        if system == "Darwin":
            return "macOS"
        elif system == "Linux":
            try:
                return distro.name()
            except:
                return "Linux"
        elif system == "Windows":
            return platform.release()
        else:
            return system
    
    def _detect_os_version(self) -> str:
        """Detect OS version."""
        system = platform.system()
        
        if system == "Darwin":
            return platform.mac_ver()[0]
        elif system == "Linux":
            try:
                return distro.version()
            except:
                return platform.release()
        elif system == "Windows":
            return platform.version()
        else:
            return platform.release()
    
    def _detect_cpu_brand(self) -> str:
        """Detect CPU brand and model."""
        system = platform.system()
        
        if system == "Darwin":
            try:
                result = subprocess.run(
                    ["sysctl", "-n", "machdep.cpu.brand_string"],
                    capture_output=True, text=True, timeout=5
                )
                return result.stdout.strip() if result.returncode == 0 else "Unknown CPU"
            except:
                return "Unknown CPU"
        
        elif system == "Linux":
            try:
                with open("/proc/cpuinfo", "r") as f:
                    for line in f:
                        if line.startswith("model name"):
                            return line.split(":", 1)[1].strip()
                return "Unknown CPU"
            except:
                return "Unknown CPU"
        
        elif system == "Windows":
            try:
                result = subprocess.run(
                    ["wmic", "cpu", "get", "name", "/value"],
                    capture_output=True, text=True, timeout=5
                )
                for line in result.stdout.split("\n"):
                    if "Name=" in line:
                        return line.split("=", 1)[1].strip()
                return "Unknown CPU"
            except:
                return "Unknown CPU"
        
        return platform.processor() or "Unknown CPU"
    
    def _detect_cpu_cores(self) -> int:
        """Detect number of CPU cores."""
        try:
            return psutil.cpu_count(logical=False) or os.cpu_count() or 4
        except:
            return 4
    
    def _detect_cpu_threads(self) -> int:
        """Detect number of CPU threads (logical cores)."""
        try:
            return psutil.cpu_count(logical=True) or os.cpu_count() or 4
        except:
            return 4
    
    def _detect_memory_gb(self) -> float:
        """Detect total system memory in GB."""
        try:
            return round(psutil.virtual_memory().total / (1024**3), 1)
        except:
            return 8.0  # Default assumption
    
    def _detect_disk_total_gb(self) -> float:
        """Detect total disk space in GB."""
        try:
            disk_usage = psutil.disk_usage('/')
            return round(disk_usage.total / (1024**3), 1)
        except:
            return 256.0  # Default assumption
    
    def _detect_disk_free_gb(self) -> float:
        """Detect free disk space in GB."""
        try:
            disk_usage = psutil.disk_usage('/')
            return round(disk_usage.free / (1024**3), 1)
        except:
            return 128.0  # Default assumption
    
    def _check_internet_connectivity(self) -> bool:
        """Check if internet connectivity is available."""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return True
        except:
            return False
    
    def _detect_proxy(self) -> bool:
        """Detect if system is behind a proxy."""
        proxy_vars = ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]
        return any(os.environ.get(var) for var in proxy_vars)
    
    def _get_proxy_config(self) -> Optional[Dict[str, str]]:
        """Get proxy configuration if available."""
        proxy_config = {}
        proxy_vars = {
            "http": ["HTTP_PROXY", "http_proxy"],
            "https": ["HTTPS_PROXY", "https_proxy"],
            "no_proxy": ["NO_PROXY", "no_proxy"]
        }
        
        for proxy_type, vars in proxy_vars.items():
            for var in vars:
                if os.environ.get(var):
                    proxy_config[proxy_type] = os.environ[var]
                    break
        
        return proxy_config if proxy_config else None
    
    def _detect_corporate_environment(self) -> bool:
        """Detect if running in corporate environment."""
        indicators = [
            self._detect_proxy(),
            "DOMAIN" in os.environ,
            "USERDNSDOMAIN" in os.environ,
            Path("/etc/krb5.conf").exists(),  # Kerberos config
        ]
        return any(indicators)
    
    def _detect_virtualization(self) -> bool:
        """Detect if running in virtualized environment."""
        try:
            system = platform.system()
            
            if system == "Linux":
                # Check common virtualization indicators
                with open("/proc/cpuinfo", "r") as f:
                    cpu_info = f.read().lower()
                    vm_indicators = ["hypervisor", "vmware", "virtualbox", "qemu", "xen"]
                    if any(indicator in cpu_info for indicator in vm_indicators):
                        return True
                
                # Check DMI information
                try:
                    result = subprocess.run(
                        ["dmidecode", "-s", "system-manufacturer"],
                        capture_output=True, text=True, timeout=5
                    )
                    manufacturer = result.stdout.strip().lower()
                    vm_manufacturers = ["vmware", "virtualbox", "microsoft corporation", "qemu"]
                    return any(vm in manufacturer for vm in vm_manufacturers)
                except:
                    pass
            
            elif system == "Darwin":
                # Check for VM indicators on macOS
                try:
                    result = subprocess.run(
                        ["sysctl", "-n", "machdep.cpu.features"],
                        capture_output=True, text=True, timeout=5
                    )
                    return "hypervisor" in result.stdout.lower()
                except:
                    pass
                    
        except:
            pass
        
        return False
    
    def _detect_package_manager(self) -> str:
        """Detect primary package manager."""
        system = platform.system()
        
        if system == "Darwin":
            if subprocess.run(["which", "brew"], capture_output=True).returncode == 0:
                return "homebrew"
            return "manual"
        
        elif system == "Linux":
            managers = [
                ("apt", "debian/ubuntu"),
                ("yum", "rhel/centos"),
                ("dnf", "fedora"),
                ("pacman", "arch"),
                ("zypper", "opensuse"),
                ("emerge", "gentoo"),
            ]
            
            for manager, distro in managers:
                if subprocess.run(["which", manager], capture_output=True).returncode == 0:
                    return manager
            return "manual"
        
        elif system == "Windows":
            if subprocess.run(["winget", "--version"], capture_output=True).returncode == 0:
                return "winget"
            elif subprocess.run(["choco", "--version"], capture_output=True).returncode == 0:
                return "chocolatey"
            return "manual"
        
        return "manual"
    
    def _detect_shell(self) -> str:
        """Detect current shell."""
        shell_env = os.environ.get("SHELL", "")
        if shell_env:
            return Path(shell_env).name
        
        # Fallback detection
        system = platform.system()
        if system == "Windows":
            return "powershell"
        else:
            return "bash"
    
    def _calculate_optimization_parameters(self, profile: SystemProfile) -> None:
        """Calculate optimization parameters based on hardware."""
        cores = profile.cpu_cores
        memory_gb = profile.memory_total_gb
        
        # Threading optimization
        if cores >= 16:
            profile.optimal_threads = 12
            profile.container_cpu = 12
        elif cores >= 12:
            profile.optimal_threads = 8
            profile.container_cpu = 8
        elif cores >= 8:
            profile.optimal_threads = 6
            profile.container_cpu = 6
        else:
            profile.optimal_threads = 4
            profile.container_cpu = 4
        
        # Memory allocation
        if memory_gb >= 64:
            profile.container_memory_gb = 32
            profile.database_shared_buffers = "8GB"
            profile.database_cache_size = "32GB"
        elif memory_gb >= 32:
            profile.container_memory_gb = 16
            profile.database_shared_buffers = "4GB"
            profile.database_cache_size = "16GB"
        elif memory_gb >= 16:
            profile.container_memory_gb = 8
            profile.database_shared_buffers = "2GB"
            profile.database_cache_size = "8GB"
        else:
            profile.container_memory_gb = 4
            profile.database_shared_buffers = "1GB"
            profile.database_cache_size = "4GB"
    
    def _classify_system_tier(self, profile: SystemProfile) -> None:
        """Classify system tier based on capabilities."""
        cores = profile.cpu_cores
        memory_gb = profile.memory_total_gb
        
        # System tier classification
        if cores >= 16 and memory_gb >= 64:
            profile.system_tier = "workstation"
            profile.performance_class = "elite"
        elif cores >= 12 and memory_gb >= 32:
            profile.system_tier = "high-end"
            profile.performance_class = "premium"
        elif cores >= 8 and memory_gb >= 16:
            profile.system_tier = "mid-range"
            profile.performance_class = "standard"
        else:
            profile.system_tier = "entry"
            profile.performance_class = "basic"
    
    def _validate_platform_support(self, profile: SystemProfile) -> None:
        """Validate that the platform is supported."""
        if profile.platform_system not in self.supported_platforms:
            raise PlatformNotSupportedError(
                profile.platform_system,
                context={"detected_profile": profile.to_dict()}
            )
        
        # Check minimum requirements
        if profile.memory_total_gb < 4:
            raise ValidationError(
                f"Insufficient memory: {profile.memory_total_gb}GB (minimum: 4GB)",
                validation_type="memory_check",
                context={"detected_memory": profile.memory_total_gb}
            )
        
        if profile.disk_free_gb < 10:
            raise ValidationError(
                f"Insufficient disk space: {profile.disk_free_gb}GB free (minimum: 10GB)",
                validation_type="disk_check", 
                context={"detected_free_space": profile.disk_free_gb}
            )
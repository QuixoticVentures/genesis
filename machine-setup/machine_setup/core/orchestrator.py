"""
Machine Setup Orchestrator

Master controller that coordinates the complete machine setup process with
comprehensive error handling, validation, and rollback capabilities.
"""

import asyncio
import logging
import time
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path
import json

from machine_setup.core.platform_detector import PlatformDetector, SystemProfile
from machine_setup.core.validation_engine import ValidationEngine
from machine_setup.core.rollback_manager import RollbackManager
from machine_setup.core.dependency_resolver import DependencyResolver
from machine_setup.config.profile_manager import ProfileManager
from machine_setup.config.configuration import Configuration
from machine_setup.core.exceptions import (
    MachineSetupError, 
    ValidationError, 
    InstallationError,
    ConfigurationError
)


@dataclass
class SetupResult:
    """Result of setup execution with detailed metrics and status."""
    
    success: bool
    duration_seconds: float
    modules_installed: List[str]
    modules_failed: List[str]
    validation_results: Dict[str, bool]
    system_profile: Dict[str, Any]
    performance_metrics: Dict[str, Any]
    error_details: Optional[Dict[str, Any]] = None
    rollback_performed: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for serialization."""
        return asdict(self)


@dataclass
class ExecutionPhase:
    """Individual phase of the setup execution plan."""
    
    name: str
    description: str
    modules: List[str]
    dependencies: List[str]
    estimated_duration: int
    parallel_execution: bool = False
    critical: bool = True
    

class MachineSetupOrchestrator:
    """
    Master orchestrator for the Machine Setup system.
    
    Coordinates all aspects of machine setup including platform detection,
    dependency resolution, module installation, validation, and rollback.
    """
    
    def __init__(
        self, 
        profile: str = "default",
        config_override: Optional[Dict[str, Any]] = None,
        dry_run: bool = False,
        verbose: bool = False
    ):
        """
        Initialize the orchestrator.
        
        Args:
            profile: Setup profile to use
            config_override: Override configuration values
            dry_run: Only validate and plan, don't execute
            verbose: Enable verbose logging
        """
        self.profile_name = profile
        self.config_override = config_override or {}
        self.dry_run = dry_run
        self.verbose = verbose
        
        # Initialize core components
        self.platform_detector = PlatformDetector()
        self.validation_engine = ValidationEngine()
        self.rollback_manager = RollbackManager()
        self.dependency_resolver = DependencyResolver()
        self.profile_manager = ProfileManager()
        
        # Runtime state
        self.system_profile: Optional[SystemProfile] = None
        self.configuration: Optional[Configuration] = None
        self.execution_plan: List[ExecutionPhase] = []
        self.start_time: float = 0
        self.progress_callback: Optional[Callable[[str, float], None]] = None
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
    
    def execute_setup(self, progress_callback: Optional[Callable[[str, float], None]] = None) -> SetupResult:
        """
        Execute complete machine setup process.
        
        Args:
            progress_callback: Optional callback for progress updates
            
        Returns:
            SetupResult with complete execution details
        """
        self.progress_callback = progress_callback
        self.start_time = time.time()
        
        try:
            self.logger.info(f"Starting Machine Setup with profile: {self.profile_name}")
            self._update_progress("Initializing setup", 0.0)
            
            # Phase 1: System Analysis and Planning
            self._update_progress("Analyzing system", 5.0)
            self.system_profile = self.platform_detector.analyze_system()
            self.logger.info(f"System detected: {self.system_profile.os_name} {self.system_profile.os_version}")
            
            # Phase 2: Load Configuration
            self._update_progress("Loading configuration", 10.0)
            self.configuration = self._load_configuration()
            self.logger.info(f"Configuration loaded for profile: {self.profile_name}")
            
            # Phase 3: Dependency Resolution and Planning
            self._update_progress("Resolving dependencies", 15.0)
            self.execution_plan = self._create_execution_plan()
            self.logger.info(f"Execution plan created with {len(self.execution_plan)} phases")
            
            # Phase 4: Pre-execution Validation
            self._update_progress("Validating prerequisites", 20.0)
            pre_validation = self.validation_engine.pre_installation_checks(
                self.system_profile, self.configuration
            )
            if not pre_validation.success:
                raise ValidationError(
                    "Pre-installation validation failed",
                    validation_type="pre_installation",
                    context=pre_validation.to_dict()
                )
            
            # Phase 5: Setup Transaction and Execution
            if not self.dry_run:
                with self.rollback_manager.transaction() as transaction:
                    result = self._execute_phases(transaction)
                    
                    # Phase 6: Post-execution Validation
                    self._update_progress("Final validation", 90.0)
                    final_validation = self.validation_engine.final_verification(
                        self.system_profile, self.configuration
                    )
                    
                    if not final_validation.success:
                        self.logger.error("Final validation failed, triggering rollback")
                        raise ValidationError(
                            "Final validation failed",
                            validation_type="final_verification",
                            context=final_validation.to_dict()
                        )
                    
                    result.validation_results = final_validation.to_dict()
            else:
                # Dry run - just validate and plan
                result = self._create_dry_run_result()
            
            self._update_progress("Setup complete", 100.0)
            duration = time.time() - self.start_time
            result.duration_seconds = duration
            
            self.logger.info(f"Machine Setup completed successfully in {duration:.1f} seconds")
            return result
            
        except Exception as e:
            self.logger.error(f"Setup failed: {str(e)}")
            return self._create_error_result(e)
    
    def _load_configuration(self) -> Configuration:
        """Load and validate configuration for the selected profile."""
        try:
            profile_config = self.profile_manager.load_profile(self.profile_name)
            
            # Apply system-specific optimizations
            optimized_config = self._apply_system_optimizations(profile_config)
            
            # Apply any configuration overrides
            if self.config_override:
                optimized_config.update(self.config_override)
            
            configuration = Configuration(
                profile_name=self.profile_name,
                system_profile=self.system_profile,
                config_data=optimized_config
            )
            
            # Validate configuration
            validation_result = configuration.validate()
            if not validation_result.is_valid:
                raise ConfigurationError(
                    f"Configuration validation failed: {validation_result.errors}",
                    config_path=self.profile_name
                )
            
            return configuration
            
        except Exception as e:
            raise ConfigurationError(
                f"Failed to load configuration: {str(e)}",
                config_path=self.profile_name
            )
    
    def _apply_system_optimizations(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Apply system-specific optimizations to configuration."""
        optimized = config.copy()
        
        # Apply threading optimizations
        if "optimizations" not in optimized:
            optimized["optimizations"] = {}
        
        opt = optimized["optimizations"]
        opt["threads"] = {
            "numpy_threads": self.system_profile.optimal_threads,
            "openblas_threads": self.system_profile.optimal_threads,
            "mkl_threads": self.system_profile.optimal_threads,
        }
        
        # Apply memory optimizations
        opt["memory"] = {
            "container_memory": f"{self.system_profile.container_memory_gb}GB",
            "database_shared_buffers": self.system_profile.database_shared_buffers,
            "database_cache_size": self.system_profile.database_cache_size,
        }
        
        # Apply platform-specific settings
        opt["platform"] = {
            "package_manager": self.system_profile.package_manager,
            "shell": self.system_profile.shell,
            "system_tier": self.system_profile.system_tier,
        }
        
        return optimized
    
    def _create_execution_plan(self) -> List[ExecutionPhase]:
        """Create optimized execution plan with dependency resolution."""
        modules = self.configuration.get_enabled_modules()
        
        # Resolve dependencies
        resolved_modules = self.dependency_resolver.resolve_dependencies(
            modules, self.system_profile
        )
        
        # Create execution phases
        phases = []
        
        # Phase 1: Base system preparation
        base_modules = [m for m in resolved_modules if m.startswith("base.")]
        if base_modules:
            phases.append(ExecutionPhase(
                name="base_setup",
                description="Base system preparation",
                modules=base_modules,
                dependencies=[],
                estimated_duration=300,  # 5 minutes
                critical=True
            ))
        
        # Phase 2: Development tools
        dev_modules = [m for m in resolved_modules if m.startswith("development.")]
        if dev_modules:
            phases.append(ExecutionPhase(
                name="development_tools",
                description="Development environment setup",
                modules=dev_modules,
                dependencies=["base_setup"],
                estimated_duration=600,  # 10 minutes
                parallel_execution=True
            ))
        
        # Phase 3: Infrastructure tools
        infra_modules = [m for m in resolved_modules if m.startswith("infrastructure.")]
        if infra_modules:
            phases.append(ExecutionPhase(
                name="infrastructure_tools", 
                description="Infrastructure and DevOps tools",
                modules=infra_modules,
                dependencies=["base_setup"],
                estimated_duration=900,  # 15 minutes
                parallel_execution=True
            ))
        
        # Phase 4: Data and analytics
        data_modules = [m for m in resolved_modules if m.startswith("data.")]
        if data_modules:
            phases.append(ExecutionPhase(
                name="data_tools",
                description="Data and analytics tools",
                modules=data_modules,
                dependencies=["base_setup", "development_tools"],
                estimated_duration=450,  # 7.5 minutes
            ))
        
        # Phase 5: Security and enterprise
        security_modules = [m for m in resolved_modules if m.startswith(("security.", "enterprise."))]
        if security_modules:
            phases.append(ExecutionPhase(
                name="security_enterprise",
                description="Security and enterprise tools",
                modules=security_modules,
                dependencies=["base_setup"],
                estimated_duration=300,  # 5 minutes
            ))
        
        # Phase 6: Productivity and optimization
        productivity_modules = [m for m in resolved_modules if m.startswith("productivity.")]
        if productivity_modules:
            phases.append(ExecutionPhase(
                name="productivity_tools",
                description="Productivity and CLI tools",
                modules=productivity_modules,
                dependencies=["base_setup"],
                estimated_duration=180,  # 3 minutes
            ))
        
        return phases
    
    def _execute_phases(self, transaction) -> SetupResult:
        """Execute all phases of the setup plan."""
        modules_installed = []
        modules_failed = []
        phase_progress = 25.0  # Starting after pre-validation
        progress_per_phase = 65.0 / len(self.execution_plan)  # Up to 90%
        
        for phase in self.execution_plan:
            self.logger.info(f"Executing phase: {phase.name}")
            self._update_progress(f"Executing {phase.description}", phase_progress)
            
            try:
                phase_result = self._execute_phase(phase, transaction)
                modules_installed.extend(phase_result.success_modules)
                modules_failed.extend(phase_result.failed_modules)
                
                if phase.critical and phase_result.failed_modules:
                    raise InstallationError(
                        f"Critical phase {phase.name} failed",
                        module_name=phase.name,
                        context={
                            "failed_modules": phase_result.failed_modules,
                            "phase_details": asdict(phase)
                        }
                    )
                
            except Exception as e:
                self.logger.error(f"Phase {phase.name} failed: {str(e)}")
                if phase.critical:
                    raise
                modules_failed.extend(phase.modules)
            
            phase_progress += progress_per_phase
        
        return SetupResult(
            success=len(modules_failed) == 0,
            duration_seconds=0,  # Will be set by caller
            modules_installed=modules_installed,
            modules_failed=modules_failed,
            validation_results={},  # Will be set by caller
            system_profile=self.system_profile.to_dict(),
            performance_metrics=self._collect_performance_metrics(),
        )
    
    def _execute_phase(self, phase: ExecutionPhase, transaction) -> 'PhaseResult':
        """Execute a single phase of the setup plan."""
        # This will be implemented with the module system
        # For now, return a placeholder result
        from dataclasses import dataclass
        
        @dataclass
        class PhaseResult:
            success_modules: List[str]
            failed_modules: List[str]
        
        # Placeholder implementation - will be replaced with actual module execution
        return PhaseResult(
            success_modules=phase.modules,
            failed_modules=[]
        )
    
    def _create_dry_run_result(self) -> SetupResult:
        """Create result for dry run execution."""
        all_modules = []
        for phase in self.execution_plan:
            all_modules.extend(phase.modules)
        
        return SetupResult(
            success=True,
            duration_seconds=0,
            modules_installed=all_modules,
            modules_failed=[],
            validation_results={"dry_run": True},
            system_profile=self.system_profile.to_dict(),
            performance_metrics={"dry_run": True},
        )
    
    def _create_error_result(self, error: Exception) -> SetupResult:
        """Create result for failed execution."""
        duration = time.time() - self.start_time if self.start_time else 0
        
        return SetupResult(
            success=False,
            duration_seconds=duration,
            modules_installed=[],
            modules_failed=[],
            validation_results={},
            system_profile=self.system_profile.to_dict() if self.system_profile else {},
            performance_metrics={},
            error_details={
                "error_type": type(error).__name__,
                "error_message": str(error),
                "error_context": getattr(error, "context", {}),
            },
            rollback_performed=self.rollback_manager.rollback_performed,
        )
    
    def _collect_performance_metrics(self) -> Dict[str, Any]:
        """Collect system performance metrics."""
        # Placeholder implementation
        return {
            "system_tier": self.system_profile.system_tier,
            "performance_class": self.system_profile.performance_class,
            "cpu_cores": self.system_profile.cpu_cores,
            "memory_gb": self.system_profile.memory_total_gb,
        }
    
    def _update_progress(self, message: str, percentage: float) -> None:
        """Update progress with callback if available."""
        self.logger.info(f"Progress {percentage:.1f}%: {message}")
        if self.progress_callback:
            self.progress_callback(message, percentage)
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        level = logging.DEBUG if self.verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('elite_setup.log')
            ]
        )
"""
Dependency Resolver

Intelligent dependency management system that resolves conflicts, manages
version compatibility, and optimizes installation order for maximum efficiency.
"""

import re
from typing import Dict, Any, List, Set, Optional, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import yaml
import json

from machine_setup.core.platform_detector import SystemProfile
from machine_setup.core.exceptions import DependencyError, ConfigurationError


@dataclass
class ModuleDependency:
    """Represents a module dependency with version constraints."""
    
    module_name: str
    version_constraint: Optional[str] = None  # e.g., ">=1.0.0", "~=2.1.0"
    optional: bool = False
    platform_specific: List[str] = field(default_factory=list)  # Platforms where this dependency applies
    conflicts_with: List[str] = field(default_factory=list)
    provides: List[str] = field(default_factory=list)  # Virtual packages this module provides
    
    def matches_platform(self, platform: str) -> bool:
        """Check if dependency applies to the given platform."""
        if not self.platform_specific:
            return True
        return platform.lower() in [p.lower() for p in self.platform_specific]


@dataclass
class ModuleDefinition:
    """Complete definition of an installation module."""
    
    name: str
    version: str
    description: str
    category: str
    platform_support: List[str]
    dependencies: List[ModuleDependency] = field(default_factory=list)
    conflicts: List[str] = field(default_factory=list)
    provides: List[str] = field(default_factory=list)
    install_size_mb: int = 0
    estimated_time_seconds: int = 60
    critical: bool = False
    
    def is_compatible_with_platform(self, platform: str) -> bool:
        """Check if module is compatible with the given platform."""
        if not self.platform_support:
            return True
        return platform.lower() in [p.lower() for p in self.platform_support]


@dataclass
class DependencyGraph:
    """Represents the complete dependency graph for resolution."""
    
    modules: Dict[str, ModuleDefinition]
    resolved_order: List[str] = field(default_factory=list)
    conflicts: List[Tuple[str, str, str]] = field(default_factory=list)  # (module1, module2, reason)
    unresolvable: List[str] = field(default_factory=list)


class DependencyResolver:
    """
    Intelligent dependency resolution system.
    
    Handles module dependencies, version constraints, conflict resolution,
    and installation order optimization for the Elite Setup system.
    """
    
    def __init__(self):
        self.module_definitions: Dict[str, ModuleDefinition] = {}
        self._load_module_definitions()
    
    def resolve_dependencies(
        self, 
        requested_modules: List[str],
        system_profile: SystemProfile,
        allow_optional: bool = True
    ) -> List[str]:
        """
        Resolve dependencies for requested modules.
        
        Args:
            requested_modules: List of module names to install
            system_profile: System characteristics for platform-specific resolution
            allow_optional: Whether to include optional dependencies
            
        Returns:
            Ordered list of modules to install (dependencies first)
            
        Raises:
            DependencyError: If dependencies cannot be resolved
        """
        try:
            # Build dependency graph
            graph = self._build_dependency_graph(
                requested_modules, 
                system_profile,
                allow_optional
            )
            
            # Check for conflicts
            if graph.conflicts:
                self._handle_conflicts(graph)
            
            # Resolve installation order
            resolved_order = self._resolve_installation_order(graph)
            
            # Validate resolution
            self._validate_resolution(resolved_order, system_profile)
            
            return resolved_order
            
        except Exception as e:
            raise DependencyError(
                f"Failed to resolve dependencies: {str(e)}",
                dependency="dependency_resolution",
                context={
                    "requested_modules": requested_modules,
                    "system_platform": system_profile.platform_system,
                }
            )
    
    def check_conflicts(self, modules: List[str]) -> List[Tuple[str, str, str]]:
        """
        Check for conflicts between modules.
        
        Args:
            modules: List of module names to check
            
        Returns:
            List of conflicts as (module1, module2, reason) tuples
        """
        conflicts = []
        
        for i, module1 in enumerate(modules):
            if module1 not in self.module_definitions:
                continue
                
            mod1_def = self.module_definitions[module1]
            
            for module2 in modules[i+1:]:
                if module2 not in self.module_definitions:
                    continue
                    
                mod2_def = self.module_definitions[module2]
                
                # Check direct conflicts
                if module2 in mod1_def.conflicts or module1 in mod2_def.conflicts:
                    conflicts.append((module1, module2, "direct_conflict"))
                
                # Check provides conflicts (both modules provide same virtual package)
                common_provides = set(mod1_def.provides) & set(mod2_def.provides)
                if common_provides:
                    conflicts.append((
                        module1, 
                        module2, 
                        f"both_provide_{','.join(common_provides)}"
                    ))
        
        return conflicts
    
    def get_module_info(self, module_name: str) -> Optional[ModuleDefinition]:
        """Get information about a specific module."""
        return self.module_definitions.get(module_name)
    
    def list_available_modules(
        self, 
        category: Optional[str] = None,
        platform: Optional[str] = None
    ) -> List[ModuleDefinition]:
        """
        List available modules with optional filtering.
        
        Args:
            category: Filter by module category
            platform: Filter by platform compatibility
            
        Returns:
            List of module definitions matching criteria
        """
        modules = list(self.module_definitions.values())
        
        if category:
            modules = [m for m in modules if m.category == category]
        
        if platform:
            modules = [m for m in modules if m.is_compatible_with_platform(platform)]
        
        return modules
    
    def estimate_installation_time(self, modules: List[str]) -> int:
        """
        Estimate total installation time for modules.
        
        Args:
            modules: List of module names
            
        Returns:
            Estimated installation time in seconds
        """
        total_time = 0
        for module_name in modules:
            if module_name in self.module_definitions:
                total_time += self.module_definitions[module_name].estimated_time_seconds
            else:
                total_time += 60  # Default estimate for unknown modules
        
        return total_time
    
    def _load_module_definitions(self):
        """Load module definitions from configuration files."""
        # This would typically load from YAML/JSON files
        # For now, we'll define the modules that correspond to startup.sh functionality
        
        self.module_definitions = {
            # Base system modules
            "base.homebrew": ModuleDefinition(
                name="base.homebrew",
                version="1.0.0",
                description="Homebrew package manager",
                category="base",
                platform_support=["Darwin"],
                dependencies=[],
                estimated_time_seconds=120,
                critical=True,
            ),
            
            "base.xcode_tools": ModuleDefinition(
                name="base.xcode_tools",
                version="1.0.0", 
                description="Xcode Command Line Tools",
                category="base",
                platform_support=["Darwin"],
                dependencies=[],
                estimated_time_seconds=300,
                critical=True,
            ),
            
            # Development language modules
            "development.python": ModuleDefinition(
                name="development.python",
                version="1.0.0",
                description="Python runtime and package manager",
                category="development",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=180,
            ),
            
            "development.nodejs": ModuleDefinition(
                name="development.nodejs",
                version="1.0.0",
                description="Node.js runtime and npm",
                category="development", 
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=120,
            ),
            
            "development.go": ModuleDefinition(
                name="development.go",
                version="1.0.0",
                description="Go programming language",
                category="development",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=90,
            ),
            
            "development.rust": ModuleDefinition(
                name="development.rust",
                version="1.0.0",
                description="Rust programming language",
                category="development",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=300,
            ),
            
            "development.java": ModuleDefinition(
                name="development.java",
                version="1.0.0",
                description="Java Development Kit",
                category="development",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=150,
            ),
            
            # Infrastructure modules
            "infrastructure.docker": ModuleDefinition(
                name="infrastructure.docker",
                version="1.0.0",
                description="Docker container runtime",
                category="infrastructure",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=240,
            ),
            
            "infrastructure.kubernetes": ModuleDefinition(
                name="infrastructure.kubernetes",
                version="1.0.0",
                description="Kubernetes CLI tools",
                category="infrastructure",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                    ModuleDependency("infrastructure.docker"),
                ],
                estimated_time_seconds=180,
            ),
            
            "infrastructure.terraform": ModuleDefinition(
                name="infrastructure.terraform",
                version="1.0.0",
                description="Infrastructure as Code tool",
                category="infrastructure",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=90,
            ),
            
            "infrastructure.cloud_tools": ModuleDefinition(
                name="infrastructure.cloud_tools",
                version="1.0.0",
                description="AWS, GCP, and Azure CLI tools",
                category="infrastructure",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                    ModuleDependency("development.python"),  # AWS CLI needs Python
                ],
                estimated_time_seconds=300,
            ),
            
            # Data modules
            "data.databases": ModuleDefinition(
                name="data.databases",
                version="1.0.0",
                description="PostgreSQL, MySQL, Redis, MongoDB",
                category="data",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=420,
            ),
            
            "data.analytics": ModuleDefinition(
                name="data.analytics",
                version="1.0.0",
                description="Data analytics and ML tools",
                category="data",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("development.python"),
                    ModuleDependency("data.databases"),
                ],
                estimated_time_seconds=600,
            ),
            
            # Security modules
            "security.tools": ModuleDefinition(
                name="security.tools",
                version="1.0.0",
                description="Security scanning and testing tools",
                category="security",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                    ModuleDependency("development.python"),
                ],
                estimated_time_seconds=300,
            ),
            
            "security.secrets": ModuleDefinition(
                name="security.secrets",
                version="1.0.0",
                description="Secrets management tools",
                category="security",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=120,
            ),
            
            # Productivity modules
            "productivity.cli_tools": ModuleDefinition(
                name="productivity.cli_tools",
                version="1.0.0",
                description="Modern CLI tools (eza, bat, fd, etc.)",
                category="productivity",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                ],
                estimated_time_seconds=180,
            ),
            
            "productivity.shell_config": ModuleDefinition(
                name="productivity.shell_config",
                version="1.0.0",
                description="Optimized shell configuration",
                category="productivity",
                platform_support=["Darwin", "Linux"],
                dependencies=[
                    ModuleDependency("productivity.cli_tools"),
                ],
                estimated_time_seconds=60,
            ),
            
            # Enterprise modules
            "enterprise.compliance": ModuleDefinition(
                name="enterprise.compliance",
                version="1.0.0",
                description="Compliance and governance tools",
                category="enterprise",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("security.tools"),
                ],
                estimated_time_seconds=240,
                critical=False,
            ),
            
            "enterprise.monitoring": ModuleDefinition(
                name="enterprise.monitoring",
                version="1.0.0",
                description="System monitoring and observability",
                category="enterprise",
                platform_support=["Darwin", "Linux", "Windows"],
                dependencies=[
                    ModuleDependency("base.homebrew", platform_specific=["Darwin"]),
                    ModuleDependency("infrastructure.docker"),
                ],
                estimated_time_seconds=300,
            ),
        }
    
    def _build_dependency_graph(
        self, 
        requested_modules: List[str],
        system_profile: SystemProfile,
        allow_optional: bool
    ) -> DependencyGraph:
        """Build complete dependency graph for requested modules."""
        graph = DependencyGraph(modules={})
        visited = set()
        
        def visit_module(module_name: str):
            if module_name in visited:
                return
            
            visited.add(module_name)
            
            if module_name not in self.module_definitions:
                graph.unresolvable.append(module_name)
                return
            
            module_def = self.module_definitions[module_name]
            
            # Check platform compatibility
            if not module_def.is_compatible_with_platform(system_profile.platform_system):
                graph.unresolvable.append(module_name)
                return
            
            graph.modules[module_name] = module_def
            
            # Process dependencies
            for dep in module_def.dependencies:
                # Check if dependency applies to this platform
                if not dep.matches_platform(system_profile.platform_system):
                    continue
                
                # Skip optional dependencies if not allowed
                if dep.optional and not allow_optional:
                    continue
                
                # Recursively visit dependency
                visit_module(dep.module_name)
        
        # Visit all requested modules and their dependencies
        for module_name in requested_modules:
            visit_module(module_name)
        
        # Check for conflicts
        all_modules = list(graph.modules.keys())
        graph.conflicts = self.check_conflicts(all_modules)
        
        return graph
    
    def _handle_conflicts(self, graph: DependencyGraph):
        """Handle conflicts in the dependency graph."""
        if not graph.conflicts:
            return
        
        # For now, raise an error on conflicts
        # In a more sophisticated implementation, we could try to resolve conflicts
        # by choosing alternative modules or versions
        
        conflict_descriptions = []
        for module1, module2, reason in graph.conflicts:
            conflict_descriptions.append(f"{module1} conflicts with {module2}: {reason}")
        
        raise DependencyError(
            f"Module conflicts detected: {'; '.join(conflict_descriptions)}",
            dependency="conflict_resolution",
            context={
                "conflicts": graph.conflicts,
                "modules": list(graph.modules.keys()),
            }
        )
    
    def _resolve_installation_order(self, graph: DependencyGraph) -> List[str]:
        """Resolve optimal installation order using topological sort."""
        # Topological sort with dependency resolution
        in_degree = {}
        adjacency = {}
        
        # Initialize graph structures
        for module_name in graph.modules:
            in_degree[module_name] = 0
            adjacency[module_name] = []
        
        # Build adjacency list and calculate in-degrees
        for module_name, module_def in graph.modules.items():
            for dep in module_def.dependencies:
                if dep.module_name in graph.modules:
                    adjacency[dep.module_name].append(module_name)
                    in_degree[module_name] += 1
        
        # Kahn's algorithm for topological sorting
        queue = [module for module, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            # Sort by priority (critical modules first, then by estimated time)
            queue.sort(key=lambda m: (
                not graph.modules[m].critical,  # Critical modules first
                graph.modules[m].estimated_time_seconds  # Then by time estimate
            ))
            
            current = queue.pop(0)
            result.append(current)
            
            # Update dependencies
            for neighbor in adjacency[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        # Check for circular dependencies
        if len(result) != len(graph.modules):
            remaining = set(graph.modules.keys()) - set(result)
            raise DependencyError(
                f"Circular dependencies detected: {remaining}",
                dependency="circular_dependency",
                context={"remaining_modules": list(remaining)}
            )
        
        return result
    
    def _validate_resolution(self, resolved_order: List[str], system_profile: SystemProfile):
        """Validate the resolved installation order."""
        installed = set()
        
        for module_name in resolved_order:
            if module_name not in self.module_definitions:
                raise DependencyError(
                    f"Unknown module in resolution: {module_name}",
                    dependency=module_name
                )
            
            module_def = self.module_definitions[module_name]
            
            # Check that all dependencies are satisfied
            for dep in module_def.dependencies:
                if not dep.matches_platform(system_profile.platform_system):
                    continue
                
                if not dep.optional and dep.module_name not in installed:
                    raise DependencyError(
                        f"Dependency {dep.module_name} not satisfied for {module_name}",
                        dependency=dep.module_name,
                        context={
                            "module": module_name,
                            "missing_dependency": dep.module_name,
                            "installed_modules": list(installed),
                        }
                    )
            
            installed.add(module_name)
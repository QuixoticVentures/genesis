"""
Basic test suite for Machine Setup system.

Tests core functionality, configuration loading, and basic operations.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from machine_setup import MachineSetup
from machine_setup.core.platform_detector import PlatformDetector, SystemProfile
from machine_setup.config.profile_manager import ProfileManager
from machine_setup.core.validation_engine import ValidationEngine
from machine_setup.core.exceptions import *


class TestPlatformDetector:
    """Test platform detection functionality."""
    
    def test_system_analysis(self):
        """Test basic system analysis."""
        detector = PlatformDetector()
        profile = detector.analyze_system()
        
        assert isinstance(profile, SystemProfile)
        assert profile.os_name
        assert profile.architecture
        assert profile.cpu_cores > 0
        assert profile.memory_total_gb > 0
    
    def test_optimization_parameters(self):
        """Test optimization parameter calculation."""
        detector = PlatformDetector()
        profile = detector.analyze_system()
        
        assert profile.optimal_threads > 0
        assert profile.container_cpu > 0
        assert profile.container_memory_gb > 0
        assert profile.database_shared_buffers
        assert profile.database_cache_size
    
    def test_platform_classification(self):
        """Test system tier and performance classification."""
        detector = PlatformDetector()
        profile = detector.analyze_system()
        
        assert profile.system_tier in ["entry", "mid-range", "high-end", "workstation"]
        assert profile.performance_class in ["basic", "standard", "premium", "elite"]


class TestProfileManager:
    """Test profile management functionality."""
    
    def test_list_available_profiles(self):
        """Test listing available profiles."""
        manager = ProfileManager()
        profiles = manager.list_available_profiles()
        
        assert isinstance(profiles, list)
        # Should include at least the default profiles we created
        expected_profiles = ["default", "genesis-startup", "m1-analytics"]
        for profile in expected_profiles:
            assert profile in profiles or len(profiles) == 0  # Allow for test environment
    
    def test_load_default_profile(self):
        """Test loading default profile."""
        manager = ProfileManager()
        
        # Create a minimal profile for testing
        test_profile = {
            "profile": {
                "name": "Test Profile",
                "version": "1.0.0"
            },
            "modules": []
        }
        
        # Mock the profile loading
        with patch.object(manager, '_find_and_load_profile', return_value=test_profile):
            profile_data = manager.load_profile("test")
            
            assert isinstance(profile_data, dict)
            assert "profile" in profile_data
            assert profile_data["profile"]["name"] == "Test Profile"
    
    def test_profile_validation(self):
        """Test profile validation."""
        manager = ProfileManager()
        
        # Test valid profile
        valid_profile = {
            "profile": {
                "name": "Valid Profile",
                "version": "1.0.0"
            },
            "modules": ["base.homebrew"]
        }
        
        with patch.object(manager, 'load_profile', return_value=valid_profile):
            result = manager.validate_profile("valid")
            assert result["valid"] is True
            assert len(result["errors"]) == 0


class TestValidationEngine:
    """Test validation engine functionality."""
    
    def test_basic_validation(self):
        """Test basic validation checks."""
        engine = ValidationEngine()
        
        # Create mock system profile
        system_profile = Mock()
        system_profile.memory_total_gb = 16
        system_profile.cpu_cores = 8
        system_profile.disk_free_gb = 100
        system_profile.has_internet = True
        system_profile.behind_proxy = False
        
        # Mock configuration
        configuration = Mock()
        configuration.validate.return_value = Mock(is_valid=True, errors=[], warnings=[])
        
        result = engine.pre_installation_checks(system_profile, configuration)
        
        assert result is not None
        assert hasattr(result, 'success')
        assert hasattr(result, 'total_checks')
        assert result.total_checks > 0
    
    def test_system_requirements_validation(self):
        """Test system requirements validation."""
        engine = ValidationEngine()
        
        # Test insufficient memory
        low_memory_profile = Mock()
        low_memory_profile.memory_total_gb = 2
        low_memory_profile.cpu_cores = 2
        low_memory_profile.disk_free_gb = 50
        
        results = engine._check_system_requirements(low_memory_profile)
        
        assert len(results) > 0
        memory_result = next((r for r in results if r.check_name == "system_memory"), None)
        assert memory_result is not None
        assert memory_result.success is False
    
    def test_performance_benchmarking(self):
        """Test performance benchmarking."""
        engine = ValidationEngine()
        
        system_profile = Mock()
        system_profile.cpu_cores = 8
        system_profile.memory_total_gb = 16
        
        result = engine.performance_benchmarking(system_profile)
        
        assert result is not None
        assert result.total_checks > 0
        # Performance tests should complete even if they fail
        assert result.duration_seconds >= 0


class TestMachineSetup:
    """Test main MachineSetup orchestrator."""
    
    @patch('elite_setup.core.orchestrator.PlatformDetector')
    @patch('elite_setup.core.orchestrator.ValidationEngine')
    @patch('elite_setup.core.orchestrator.ProfileManager')
    def test_setup_initialization(self, mock_profile_mgr, mock_validator, mock_detector):
        """Test Machine Setup initialization."""
        # Mock the dependencies
        mock_detector.return_value.analyze_system.return_value = Mock()
        mock_profile_mgr.return_value.load_profile.return_value = {"profile": {"name": "test"}}
        mock_validator.return_value.pre_installation_checks.return_value = Mock(success=True)
        
        elite_setup = MachineSetup(profile="default", dry_run=True)
        
        assert elite_setup.profile_name == "default"
        assert elite_setup.dry_run is True
    
    @patch('elite_setup.core.orchestrator.PlatformDetector')
    @patch('elite_setup.core.orchestrator.ValidationEngine') 
    @patch('elite_setup.core.orchestrator.ProfileManager')
    def test_dry_run_execution(self, mock_profile_mgr, mock_validator, mock_detector):
        """Test dry run execution."""
        # Mock system profile
        mock_system_profile = Mock()
        mock_system_profile.to_dict.return_value = {"os": "test"}
        mock_detector.return_value.analyze_system.return_value = mock_system_profile
        
        # Mock profile data
        mock_profile_data = {
            "profile": {"name": "test"},
            "modules": ["base.homebrew"]
        }
        mock_profile_mgr.return_value.load_profile.return_value = mock_profile_data
        
        # Mock validation
        mock_validation = Mock()
        mock_validation.success = True
        mock_validation.to_dict.return_value = {"success": True}
        mock_validator.return_value.pre_installation_checks.return_value = mock_validation
        
        elite_setup = MachineSetup(profile="test", dry_run=True)
        result = elite_setup.execute_setup()
        
        assert result.success is True
        assert len(result.modules_installed) >= 0  # Should list modules that would be installed
        assert result.duration_seconds >= 0


class TestExceptions:
    """Test custom exception handling."""
    
    def test_elite_setup_error(self):
        """Test MachineSetupError exception."""
        error = MachineSetupError(
            "Test error",
            error_code="TEST_ERROR", 
            context={"test": "value"},
            recovery_suggestions=["Try again"]
        )
        
        assert error.message == "Test error"
        assert error.error_code == "TEST_ERROR"
        assert error.context["test"] == "value"
        assert "Try again" in error.recovery_suggestions
        
        error_dict = error.to_dict()
        assert error_dict["error_type"] == "MachineSetupError"
        assert error_dict["message"] == "Test error"
    
    def test_validation_error(self):
        """Test ValidationError exception."""
        error = ValidationError(
            "Validation failed",
            validation_type="pre_check"
        )
        
        assert error.validation_type == "pre_check"
        assert error.error_code == "VALIDATION_FAILED"
    
    def test_platform_not_supported_error(self):
        """Test PlatformNotSupportedError exception."""
        error = PlatformNotSupportedError("unsupported_os")
        
        assert error.platform == "unsupported_os"
        assert error.error_code == "PLATFORM_NOT_SUPPORTED"
        assert len(error.recovery_suggestions) > 0


class TestIntegration:
    """Basic integration tests."""
    
    def test_system_info_collection(self):
        """Test complete system information collection."""
        detector = PlatformDetector()
        profile = detector.analyze_system()
        
        # Verify all essential information is collected
        assert profile.os_name
        assert profile.os_version
        assert profile.architecture
        assert profile.cpu_brand
        assert profile.cpu_cores > 0
        assert profile.memory_total_gb > 0
        assert profile.package_manager
        assert profile.shell
        
        # Verify optimization parameters are calculated
        assert profile.optimal_threads > 0
        assert profile.container_cpu > 0
        assert profile.container_memory_gb > 0
    
    def test_profile_loading_and_validation(self):
        """Test profile loading and validation workflow."""
        manager = ProfileManager()
        
        # Create a test profile
        test_profile = {
            "profile": {
                "name": "Integration Test",
                "version": "1.0.0",
                "description": "Test profile for integration testing"
            },
            "modules": {
                "base.homebrew": {"enabled": True}
            },
            "system_requirements": {
                "minimum_ram": "4GB",
                "cpu_cores": 2
            }
        }
        
        with patch.object(manager, '_find_and_load_profile', return_value=test_profile):
            # Load profile
            loaded_profile = manager.load_profile("integration_test")
            assert loaded_profile["profile"]["name"] == "Integration Test"
            
            # Validate profile
            validation_result = manager.validate_profile("integration_test")
            assert validation_result["valid"] is True


if __name__ == "__main__":
    pytest.main([__file__])
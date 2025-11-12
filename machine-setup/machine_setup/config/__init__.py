"""
Configuration Management System

Comprehensive configuration management for the Elite Setup system including
profile management, template processing, and validation.
"""

from machine_setup.config.configuration import Configuration
from machine_setup.config.profile_manager import ProfileManager

__all__ = ["Configuration", "ProfileManager"]
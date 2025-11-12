#!/usr/bin/env python3
"""
Machine Setup Automation System
Enterprise-grade machine setup and configuration automation.
"""

from setuptools import setup, find_packages
import os

# Read the README file for long description
def read_file(filename):
    with open(os.path.join(os.path.dirname(__file__), filename), encoding='utf-8') as f:
        return f.read()

# Read requirements
def read_requirements(filename):
    with open(os.path.join(os.path.dirname(__file__), 'requirements', filename), encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="machine-setup",
    version="2.0.0",
    description="Enterprise-grade machine setup and configuration automation system",
    long_description=read_file("README.md"),
    long_description_content_type="text/markdown",
    author="Genesis Engineering",
    author_email="engineering@genesis.dev",
    url="https://github.com/genesis/machine-setup",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Build Tools",
        "Topic :: System :: Installation/Setup",
        "Topic :: System :: Systems Administration",
    ],
    python_requires=">=3.9",
    install_requires=read_requirements("base.txt"),
    extras_require={
        "dev": read_requirements("dev.txt"),
        "enterprise": read_requirements("enterprise.txt"),
        "testing": read_requirements("testing.txt"),
    },
    entry_points={
        "console_scripts": [
            "machine-setup=machine_setup.cli.main:main",
            "genesis-setup=machine_setup.cli.main:main",  # Genesis-specific alias
        ],
    },
    include_package_data=True,
    package_data={
        "machine_setup": [
            "config/**/*.yml",
            "config/**/*.yaml", 
            "config/**/*.json",
            "config/**/*.toml",
            "platform/**/*.sh",
            "platform/**/*.ps1",
            "templates/**/*",
        ],
    },
    zip_safe=False,
    keywords="automation setup configuration devops enterprise machine development",
    project_urls={
        "Bug Reports": "https://github.com/genesis/machine-setup/issues",
        "Source": "https://github.com/genesis/machine-setup",
        "Documentation": "https://github.com/genesis/machine-setup/docs",
    },
)
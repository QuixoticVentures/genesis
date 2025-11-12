"""
Main CLI Interface for Machine Setup

Comprehensive command-line interface with Genesis integration and legacy migration support.
"""

import sys
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.panel import Panel
from rich import print as rich_print

from machine_setup import MachineSetup, ProfileManager, __version__
from machine_setup.core.exceptions import MachineSetupError
from machine_setup.cli.migration import LegacyMigrator


console = Console()


@click.group()
@click.version_option(version=__version__)
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.option('--config-dir', type=click.Path(exists=True, path_type=Path), 
              help='Custom configuration directory')
@click.pass_context
def cli(ctx, verbose: bool, config_dir: Optional[Path]):
    """
    Machine Setup - Enterprise-grade development environment automation.
    
    Transform any machine into a 99.999th percentile development environment with
    comprehensive toolchains, optimized configurations, and enterprise features.
    """
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['config_dir'] = config_dir


@cli.command()
@click.option('--profile', '-p', default='default', help='Setup profile to use')
@click.option('--dry-run', is_flag=True, help='Show what would be installed without executing')
@click.option('--config-file', type=click.Path(exists=True, path_type=Path), 
              help='Custom configuration file')
@click.option('--override', multiple=True, help='Override configuration values (key=value)')
@click.option('--skip-validation', is_flag=True, help='Skip pre-installation validation')
@click.option('--continue-on-error', is_flag=True, help='Continue installation if non-critical modules fail')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.pass_context
def setup(
    ctx,
    profile: str,
    dry_run: bool,
    config_file: Optional[Path],
    override: List[str],
    skip_validation: bool,
    continue_on_error: bool,
    verbose: bool
):
    """
    Execute machine setup with the specified profile.
    
    Examples:
        machine-setup setup --profile genesis-startup
        machine-setup setup --profile m1-analytics --dry-run
        machine-setup setup --override "optimizations.threads.numpy_threads=8"
    """
    # Use local verbose flag or global verbose flag (local overrides global)
    global_verbose = ctx.obj.get('verbose', False)
    effective_verbose = verbose or global_verbose
    
    try:
        # Parse configuration overrides with validation
        config_overrides = {}
        for override_str in override:
            if '=' not in override_str:
                console.print(f"[red]Error: Invalid override syntax '{override_str}'[/red]")
                console.print("[yellow]Override format must be: key=value[/yellow]")
                console.print("[dim]Examples:[/dim]")
                console.print("[dim]  • optimizations.threads.numpy_threads=8[/dim]")
                console.print("[dim]  • modules.development.python.version=3.12[/dim]")
                sys.exit(1)
            
            key, value = override_str.split('=', 1)
            if not key.strip():
                console.print(f"[red]Error: Empty key in override '{override_str}'[/red]")
                console.print("[yellow]Key cannot be empty before '=' sign[/yellow]")
                sys.exit(1)
            
            # Try to parse as JSON first, then treat as string
            try:
                parsed_value = json.loads(value)
            except:
                parsed_value = value  # Keep as string if JSON parsing fails
            
            config_overrides[key.strip()] = parsed_value
        
        console.print(Panel.fit(
            f"🚀 [bold blue]Machine Setup[/bold blue]\n"
            f"Profile: [cyan]{profile}[/cyan]\n"
            f"Mode: [yellow]{'Dry Run' if dry_run else 'Execute'}[/yellow]",
            title="Setup Configuration"
        ))
        
        # Initialize setup system
        machine_setup = MachineSetup(
            profile=profile,
            config_override=config_overrides,
            dry_run=dry_run,
            verbose=effective_verbose
        )
        
        # Execute setup with progress tracking
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console
        ) as progress:
            
            task = progress.add_task("Setting up machine...", total=100)
            
            def progress_callback(message: str, percentage: float):
                progress.update(task, completed=percentage, description=message)
            
            result = machine_setup.execute_setup(progress_callback)
        
        # Check result success BEFORE displaying
        if not result.success:
            # Show error details instead of success message
            if result.error_details:
                console.print(f"[red]Setup failed: {result.error_details.get('error_message', 'Unknown error')}[/red]")
                if effective_verbose:
                    console.print(f"[dim]Context: {result.error_details.get('error_context', {})}[/dim]")
            else:
                console.print("[red]Setup failed: Unknown error[/red]")
            sys.exit(1)
        
        # Only display results if successful
        _display_setup_result(result, dry_run)
            
    except MachineSetupError as e:
        console.print(f"[red]Setup failed: {e.message}[/red]")
        if effective_verbose:
            console.print(f"[dim]Error details: {e.to_dict()}[/dim]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Unexpected error: {str(e)}[/red]")
        if effective_verbose:
            import traceback
            console.print(f"[dim]{traceback.format_exc()}[/dim]")
        sys.exit(1)


@cli.command()
@click.option('--category', help='Filter by module category')
@click.option('--platform', help='Filter by platform compatibility')
@click.option('--show-details', is_flag=True, help='Show detailed module information')
def list_profiles(category: Optional[str], platform: Optional[str], show_details: bool):
    """List available setup profiles."""
    try:
        profile_manager = ProfileManager()
        profiles = profile_manager.list_available_profiles()
        
        if not profiles:
            console.print("[yellow]No profiles found.[/yellow]")
            return
        
        if show_details:
            for profile_name in profiles:
                try:
                    info = profile_manager.get_profile_info(profile_name)
                    _display_profile_info(info)
                except Exception as e:
                    console.print(f"[red]Error loading profile {profile_name}: {str(e)}[/red]")
        else:
            table = Table(title="Available Profiles")
            table.add_column("Profile Name", style="cyan")
            table.add_column("Description", style="white")
            table.add_column("Target %ile", justify="right", style="green")
            
            for profile_name in profiles:
                try:
                    info = profile_manager.get_profile_info(profile_name)
                    table.add_row(
                        profile_name,
                        info['description'][:60] + "..." if len(info['description']) > 60 else info['description'],
                        f"{info['target_percentile']}"
                    )
                except Exception:
                    table.add_row(profile_name, "[red]Error loading profile[/red]", "?")
            
            console.print(table)
            
    except Exception as e:
        console.print(f"[red]Failed to list profiles: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('profile_name')
def info(profile_name: str):
    """Show detailed information about a specific profile."""
    try:
        profile_manager = ProfileManager()
        info = profile_manager.get_profile_info(profile_name)
        _display_profile_info(info, detailed=True)
        
    except Exception as e:
        console.print(f"[red]Failed to get profile info: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('profile_name')
def validate(profile_name: str):
    """Validate a profile configuration."""
    try:
        profile_manager = ProfileManager()
        result = profile_manager.validate_profile(profile_name)
        
        if result['valid']:
            console.print(f"[green]✅ Profile '{profile_name}' is valid[/green]")
        else:
            console.print(f"[red]❌ Profile '{profile_name}' has errors:[/red]")
            for error in result['errors']:
                console.print(f"  [red]• {error}[/red]")
        
        if result['warnings']:
            console.print(f"[yellow]⚠️  Warnings:[/yellow]")
            for warning in result['warnings']:
                console.print(f"  [yellow]• {warning}[/yellow]")
                
    except Exception as e:
        console.print(f"[red]Failed to validate profile: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--from-script', type=click.Path(exists=True, path_type=Path),
              help='Migrate from legacy script (startup.sh or package.sh)')
@click.option('--to-profile', help='Target profile name for migration')
@click.option('--analyze-only', is_flag=True, help='Only analyze legacy script without migration')
def migrate(from_script: Optional[Path], to_profile: Optional[str], analyze_only: bool):
    """
    Migrate from legacy setup scripts to Machine Setup profiles.
    
    Examples:
        machine-setup migrate --from-script ../machine_setup/startup.sh
        machine-setup migrate --analyze-only --from-script ../machine_setup/package.sh
    """
    try:
        migrator = LegacyMigrator()
        
        if from_script:
            console.print(f"🔄 [blue]Analyzing legacy script:[/blue] {from_script}")
            
            analysis = migrator.analyze_script(from_script)
            _display_migration_analysis(analysis)
            
            if not analyze_only and to_profile:
                console.print(f"\n🚀 [blue]Migrating to profile:[/blue] {to_profile}")
                migration_result = migrator.migrate_to_profile(from_script, to_profile)
                _display_migration_result(migration_result)
        else:
            # Interactive migration
            console.print("🔄 [blue]Interactive Legacy Migration[/blue]")
            migrator.interactive_migration()
            
    except Exception as e:
        console.print(f"[red]Migration failed: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--output-format', type=click.Choice(['json', 'yaml', 'table']), default='table',
              help='Output format for system information')
def system_info(output_format: str):
    """Display comprehensive system information and compatibility."""
    try:
        from machine_setup.core.platform_detector import PlatformDetector
        
        detector = PlatformDetector()
        profile = detector.analyze_system()
        
        if output_format == 'json':
            console.print_json(data=profile.to_dict())
        elif output_format == 'yaml':
            import yaml
            console.print(yaml.dump(profile.to_dict(), default_flow_style=False))
        else:
            _display_system_info_table(profile)
            
    except Exception as e:
        console.print(f"[red]Failed to get system info: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--profile', help='Profile to check compatibility against')
def doctor(profile: Optional[str]):
    """Run comprehensive system diagnostics and compatibility checks."""
    try:
        console.print(Panel.fit(
            "🏥 [bold blue]Machine Setup Doctor[/bold blue]\n"
            "Running comprehensive system diagnostics...",
            title="System Health Check"
        ))
        
        from machine_setup.core.platform_detector import PlatformDetector
        from machine_setup.core.validation_engine import ValidationEngine
        
        # System detection
        detector = PlatformDetector()
        system_profile = detector.analyze_system()
        
        # Validation
        validator = ValidationEngine()
        
        # If profile specified, load configuration
        configuration = None
        if profile:
            from machine_setup.config.profile_manager import ProfileManager
            from machine_setup.config.configuration import Configuration
            
            profile_manager = ProfileManager()
            profile_data = profile_manager.load_profile(profile)
            configuration = Configuration(profile, system_profile, profile_data)
        
        # Run pre-installation checks
        if configuration:
            validation_result = validator.pre_installation_checks(system_profile, configuration)
        else:
            # Basic system validation without specific profile
            validation_result = validator.pre_installation_checks(system_profile, None)
        
        _display_doctor_results(system_profile, validation_result, profile)
        
    except Exception as e:
        console.print(f"[red]Health check failed: {str(e)}[/red]")
        sys.exit(1)


def _display_setup_result(result, dry_run: bool):
    """Display setup execution results."""
    if dry_run:
        console.print(Panel.fit(
            f"✅ [green]Dry run completed successfully[/green]\n"
            f"Duration: {result.duration_seconds:.1f} seconds\n"
            f"Modules to install: {len(result.modules_installed)}\n"
            f"No actual changes made to system.",
            title="Dry Run Results"
        ))
    else:
        status_color = "green" if result.success else "red"
        status_icon = "✅" if result.success else "❌"
        
        console.print(Panel.fit(
            f"{status_icon} [bold {status_color}]Setup {'completed successfully' if result.success else 'failed'}[/bold {status_color}]\n"
            f"Duration: {result.duration_seconds:.1f} seconds\n"
            f"Modules installed: {len(result.modules_installed)}\n" + 
            (f"Modules failed: {len(result.modules_failed)}" if result.modules_failed else ""),
            title="Setup Results"
        ))
    
    if result.modules_installed:
        table = Table(title="Installed Modules")
        table.add_column("Module", style="cyan")
        table.add_column("Status", style="green")
        
        for module in result.modules_installed:
            table.add_row(module, "✅ Installed")
        
        console.print(table)
    
    if result.modules_failed:
        table = Table(title="Failed Modules")
        table.add_column("Module", style="cyan") 
        table.add_column("Status", style="red")
        
        for module in result.modules_failed:
            table.add_row(module, "❌ Failed")
        
        console.print(table)


def _display_profile_info(info: Dict[str, Any], detailed: bool = False):
    """Display profile information."""
    console.print(Panel.fit(
        f"[bold cyan]{info['name']}[/bold cyan]\n"
        f"{info['description']}\n\n"
        f"Version: [yellow]{info['version']}[/yellow]\n"
        f"Target Percentile: [green]{info['target_percentile']}[/green]\n"
        f"Modules: [blue]{info['modules']}[/blue]" +
        (f"\nInherits: [magenta]{info['inherits']}[/magenta]" if info.get('inherits') else "") +
        (f"\nIncludes: [magenta]{', '.join(info['includes'])}[/magenta]" if info.get('includes') else ""),
        title=f"Profile: {info['name']}"
    ))
    
    if detailed and info.get('system_requirements'):
        req_table = Table(title="System Requirements")
        req_table.add_column("Requirement", style="cyan")
        req_table.add_column("Value", style="white")
        
        for key, value in info['system_requirements'].items():
            req_table.add_row(key.replace('_', ' ').title(), str(value))
        
        console.print(req_table)


def _display_migration_analysis(analysis: Dict[str, Any]):
    """Display legacy script migration analysis."""
    console.print(Panel.fit(
        f"📊 [bold]Script Analysis Results[/bold]\n"
        f"Detected tools: [cyan]{len(analysis.get('tools', []))}[/cyan]\n"
        f"Shell functions: [yellow]{len(analysis.get('functions', []))}[/yellow]\n"
        f"Configuration files: [green]{len(analysis.get('configs', []))}[/green]\n"
        f"Estimated complexity: [magenta]{analysis.get('complexity', 'Unknown')}[/magenta]",
        title="Migration Analysis"
    ))


def _display_migration_result(result: Dict[str, Any]):
    """Display migration results."""
    status_color = "green" if result.get('success') else "red"
    status_icon = "✅" if result.get('success') else "❌"
    
    console.print(Panel.fit(
        f"{status_icon} [bold {status_color}]Migration {'completed' if result.get('success') else 'failed'}[/bold {status_color}]\n"
        f"Profile created: [cyan]{result.get('profile_name', 'N/A')}[/cyan]\n"
        f"Modules mapped: [blue]{len(result.get('mapped_modules', []))}[/blue]",
        title="Migration Results"
    ))


def _display_system_info_table(profile):
    """Display system information in table format."""
    # Basic system info
    basic_table = Table(title="System Information")
    basic_table.add_column("Property", style="cyan")
    basic_table.add_column("Value", style="white")
    
    basic_info = [
        ("Operating System", f"{profile.os_name} {profile.os_version}"),
        ("Architecture", profile.architecture),
        ("CPU", profile.cpu_brand),
        ("CPU Cores", str(profile.cpu_cores)),
        ("CPU Threads", str(profile.cpu_threads)),
        ("Memory", f"{profile.memory_total_gb}GB"),
        ("Disk Space", f"{profile.disk_total_gb}GB total, {profile.disk_free_gb}GB free"),
        ("System Tier", profile.system_tier.title()),
        ("Performance Class", profile.performance_class.title()),
    ]
    
    for prop, value in basic_info:
        basic_table.add_row(prop, value)
    
    console.print(basic_table)
    
    # Optimization parameters
    opt_table = Table(title="Optimization Parameters")
    opt_table.add_column("Parameter", style="cyan")
    opt_table.add_column("Value", style="green")
    
    opt_info = [
        ("Optimal Threads", str(profile.optimal_threads)),
        ("Container CPU", str(profile.container_cpu)),
        ("Container Memory", f"{profile.container_memory_gb}GB"),
        ("Database Shared Buffers", profile.database_shared_buffers),
        ("Database Cache Size", profile.database_cache_size),
    ]
    
    for param, value in opt_info:
        opt_table.add_row(param, value)
    
    console.print(opt_table)
    
    # Environment info
    env_table = Table(title="Environment")
    env_table.add_column("Property", style="cyan")
    env_table.add_column("Status", style="white")
    
    env_info = [
        ("Internet Connectivity", "✅ Available" if profile.has_internet else "❌ Not Available"),
        ("Behind Proxy", "✅ Yes" if profile.behind_proxy else "❌ No"),
        ("Corporate Environment", "✅ Yes" if profile.is_corporate else "❌ No"),
        ("Virtualized", "✅ Yes" if profile.is_virtualized else "❌ No"),
        ("Package Manager", profile.package_manager.title()),
        ("Shell", profile.shell),
    ]
    
    for prop, status in env_info:
        env_table.add_row(prop, status)
    
    console.print(env_table)


def _display_doctor_results(system_profile, validation_result, profile_name: Optional[str]):
    """Display doctor diagnostic results."""
    # Overall health status
    overall_status = "🟢 Healthy" if validation_result.success else "🔴 Issues Found"
    status_color = "green" if validation_result.success else "red"
    
    console.print(Panel.fit(
        f"[bold {status_color}]{overall_status}[/bold {status_color}]\n"
        f"Total Checks: [blue]{validation_result.total_checks}[/blue]\n"
        f"Passed: [green]{validation_result.passed_checks}[/green]\n"
        f"Failed: [red]{validation_result.failed_checks}[/red]\n"
        f"Warnings: [yellow]{validation_result.warnings}[/yellow]" +
        (f"\nProfile Tested: [cyan]{profile_name}[/cyan]" if profile_name else ""),
        title="Health Check Results"
    ))
    
    # Detailed results
    if validation_result.results:
        results_table = Table(title="Detailed Check Results")
        results_table.add_column("Check", style="cyan")
        results_table.add_column("Status", style="white") 
        results_table.add_column("Message", style="dim")
        
        for result in validation_result.results:
            status_icon = "✅" if result.success else "❌"
            if result.severity == "warning":
                status_icon = "⚠️"
            
            results_table.add_row(
                result.check_name.replace('_', ' ').title(),
                status_icon,
                result.message[:80] + "..." if len(result.message) > 80 else result.message
            )
        
        console.print(results_table)


def main():
    """Main entry point for the CLI."""
    try:
        cli()
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"[red]Unexpected error: {str(e)}[/red]")
        sys.exit(1)


if __name__ == '__main__':
    main()
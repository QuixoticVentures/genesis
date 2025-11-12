"""
Rollback Manager

Comprehensive state management and recovery system with transaction-like
rollback capabilities, state snapshots, and dependency-aware recovery.
"""

import json
import shutil
import subprocess
import time
from contextlib import contextmanager
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable, Union
import pickle
import uuid

from machine_setup.core.exceptions import RollbackError, MachineSetupError


@dataclass
class StateSnapshot:
    """Snapshot of system state at a point in time."""
    
    snapshot_id: str
    timestamp: float
    description: str
    files: Dict[str, str]  # path -> backup_location
    commands: List[str]    # Commands to undo changes
    environment: Dict[str, str]  # Environment variables
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return asdict(self)


@dataclass
class RollbackAction:
    """Individual rollback action."""
    
    action_id: str
    action_type: str  # "file_restore", "command", "package_remove", etc.
    description: str
    data: Dict[str, Any]
    dependencies: List[str]  # Other actions this depends on
    executed: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return asdict(self)


class RollbackTransaction:
    """Context manager for rollback transactions."""
    
    def __init__(self, rollback_manager: 'RollbackManager', description: str):
        self.rollback_manager = rollback_manager
        self.description = description
        self.transaction_id = str(uuid.uuid4())
        self.actions: List[RollbackAction] = []
        self.committed = False
        
    def __enter__(self):
        self.rollback_manager._start_transaction(self)
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Exception occurred, trigger rollback
            self.rollback_manager._rollback_transaction(self)
        else:
            # Success, commit transaction
            self.rollback_manager._commit_transaction(self)
    
    def add_action(self, action: RollbackAction):
        """Add a rollback action to this transaction."""
        self.actions.append(action)
    
    def register_file_backup(self, file_path: Union[str, Path]) -> str:
        """Register a file for backup before modification."""
        return self.rollback_manager.backup_file(str(file_path), self.transaction_id)
    
    def register_command_undo(self, undo_command: str, description: str):
        """Register a command to undo an operation."""
        action = RollbackAction(
            action_id=str(uuid.uuid4()),
            action_type="command",
            description=description,
            data={"command": undo_command},
            dependencies=[]
        )
        self.add_action(action)
    
    def register_package_install(self, package_manager: str, package_name: str):
        """Register a package installation for potential removal."""
        uninstall_commands = {
            "homebrew": f"brew uninstall {package_name}",
            "apt": f"sudo apt remove -y {package_name}",
            "yum": f"sudo yum remove -y {package_name}",
            "dnf": f"sudo dnf remove -y {package_name}",
            "pacman": f"sudo pacman -R --noconfirm {package_name}",
            "winget": f"winget uninstall {package_name}",
        }
        
        if package_manager in uninstall_commands:
            self.register_command_undo(
                uninstall_commands[package_manager],
                f"Remove package {package_name}"
            )


class RollbackManager:
    """
    Comprehensive rollback and recovery system.
    
    Provides transaction-like rollback capabilities with state snapshots,
    file backups, and dependency-aware recovery operations.
    """
    
    def __init__(self, backup_dir: Optional[Path] = None):
        """
        Initialize rollback manager.
        
        Args:
            backup_dir: Directory for storing backups and state snapshots
        """
        self.backup_dir = backup_dir or Path.home() / ".elite_setup" / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        self.snapshots: Dict[str, StateSnapshot] = {}
        self.active_transactions: Dict[str, RollbackTransaction] = {}
        self.rollback_performed = False
        
        # Load existing snapshots
        self._load_snapshots()
    
    @contextmanager
    def transaction(self, description: str = "Elite Setup Transaction"):
        """
        Create a rollback transaction context.
        
        Args:
            description: Description of the transaction
            
        Yields:
            RollbackTransaction object
        """
        transaction = RollbackTransaction(self, description)
        try:
            yield transaction
        except Exception as e:
            # Exception will trigger rollback in transaction.__exit__
            raise
    
    def create_snapshot(self, description: str, paths_to_backup: List[str] = None) -> str:
        """
        Create a complete system state snapshot.
        
        Args:
            description: Description of the snapshot
            paths_to_backup: Specific paths to backup (optional)
            
        Returns:
            Snapshot ID
        """
        snapshot_id = str(uuid.uuid4())
        timestamp = time.time()
        
        # Default paths to backup
        if paths_to_backup is None:
            paths_to_backup = [
                str(Path.home() / ".zshrc"),
                str(Path.home() / ".bashrc"),
                str(Path.home() / ".bash_profile"),
                str(Path.home() / ".profile"),
                str(Path.home() / ".gitconfig"),
                "/etc/hosts",
                "/etc/ssh/ssh_config",
            ]
        
        # Create snapshot directory
        snapshot_dir = self.backup_dir / snapshot_id
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup files
        backed_up_files = {}
        for path_str in paths_to_backup:
            path = Path(path_str)
            if path.exists():
                backup_location = snapshot_dir / path.name
                try:
                    shutil.copy2(path, backup_location)
                    backed_up_files[str(path)] = str(backup_location)
                except Exception as e:
                    # Log but don't fail snapshot creation
                    pass
        
        # Capture environment
        import os
        environment = dict(os.environ)
        
        # Create snapshot
        snapshot = StateSnapshot(
            snapshot_id=snapshot_id,
            timestamp=timestamp,
            description=description,
            files=backed_up_files,
            commands=[],  # Commands will be added as operations are performed
            environment=environment,
            metadata={
                "created_by": "elite_setup",
                "system": self._get_system_info(),
            }
        )
        
        self.snapshots[snapshot_id] = snapshot
        self._save_snapshot(snapshot)
        
        return snapshot_id
    
    def backup_file(self, file_path: str, transaction_id: str = None) -> str:
        """
        Backup a single file before modification.
        
        Args:
            file_path: Path to file to backup
            transaction_id: Associated transaction ID
            
        Returns:
            Path to backup file
        """
        source_path = Path(file_path)
        if not source_path.exists():
            raise RollbackError(f"File to backup does not exist: {file_path}")
        
        # Create backup filename with timestamp
        timestamp = int(time.time())
        backup_name = f"{source_path.name}.{timestamp}.backup"
        
        if transaction_id:
            backup_location = self.backup_dir / transaction_id / backup_name
            backup_location.parent.mkdir(parents=True, exist_ok=True)
        else:
            backup_location = self.backup_dir / backup_name
        
        try:
            shutil.copy2(source_path, backup_location)
            return str(backup_location)
        except Exception as e:
            raise RollbackError(
                f"Failed to backup file {file_path}: {str(e)}",
                rollback_point=file_path
            )
    
    def restore_file(self, original_path: str, backup_path: str):
        """
        Restore a file from backup.
        
        Args:
            original_path: Original file location
            backup_path: Backup file location
        """
        backup_file = Path(backup_path)
        original_file = Path(original_path)
        
        if not backup_file.exists():
            raise RollbackError(f"Backup file not found: {backup_path}")
        
        try:
            # Create parent directories if needed
            original_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Restore file
            shutil.copy2(backup_file, original_file)
            
        except Exception as e:
            raise RollbackError(
                f"Failed to restore file {original_path}: {str(e)}",
                rollback_point=original_path
            )
    
    def execute_rollback(self, snapshot_id: str = None, transaction_id: str = None) -> bool:
        """
        Execute rollback to a previous state.
        
        Args:
            snapshot_id: Snapshot to rollback to (optional)
            transaction_id: Transaction to rollback (optional)
            
        Returns:
            True if rollback successful
        """
        try:
            self.rollback_performed = True
            
            if transaction_id and transaction_id in self.active_transactions:
                return self._rollback_transaction_by_id(transaction_id)
            elif snapshot_id and snapshot_id in self.snapshots:
                return self._rollback_to_snapshot(snapshot_id)
            else:
                # Rollback latest snapshot
                if self.snapshots:
                    latest_snapshot_id = max(
                        self.snapshots.keys(),
                        key=lambda k: self.snapshots[k].timestamp
                    )
                    return self._rollback_to_snapshot(latest_snapshot_id)
                else:
                    raise RollbackError("No snapshots available for rollback")
                    
        except Exception as e:
            raise RollbackError(f"Rollback failed: {str(e)}")
    
    def _start_transaction(self, transaction: RollbackTransaction):
        """Start a new transaction."""
        self.active_transactions[transaction.transaction_id] = transaction
        
        # Create initial snapshot for this transaction
        transaction.initial_snapshot = self.create_snapshot(
            f"Pre-transaction snapshot: {transaction.description}"
        )
    
    def _commit_transaction(self, transaction: RollbackTransaction):
        """Commit a transaction (remove from active transactions)."""
        if transaction.transaction_id in self.active_transactions:
            del self.active_transactions[transaction.transaction_id]
        transaction.committed = True
    
    def _rollback_transaction(self, transaction: RollbackTransaction):
        """Rollback a failed transaction."""
        try:
            self.rollback_performed = True
            
            # Execute rollback actions in reverse dependency order
            actions_to_execute = self._sort_actions_for_rollback(transaction.actions)
            
            for action in reversed(actions_to_execute):
                self._execute_rollback_action(action)
            
            # Remove from active transactions
            if transaction.transaction_id in self.active_transactions:
                del self.active_transactions[transaction.transaction_id]
                
        except Exception as e:
            raise RollbackError(
                f"Transaction rollback failed: {str(e)}",
                rollback_point=transaction.transaction_id
            )
    
    def _rollback_transaction_by_id(self, transaction_id: str) -> bool:
        """Rollback a specific transaction by ID."""
        if transaction_id not in self.active_transactions:
            raise RollbackError(f"Transaction {transaction_id} not found")
        
        transaction = self.active_transactions[transaction_id]
        self._rollback_transaction(transaction)
        return True
    
    def _rollback_to_snapshot(self, snapshot_id: str) -> bool:
        """Rollback to a specific snapshot."""
        if snapshot_id not in self.snapshots:
            raise RollbackError(f"Snapshot {snapshot_id} not found")
        
        snapshot = self.snapshots[snapshot_id]
        
        try:
            # Restore files
            for original_path, backup_path in snapshot.files.items():
                if Path(backup_path).exists():
                    self.restore_file(original_path, backup_path)
            
            # Execute rollback commands
            for command in snapshot.commands:
                try:
                    subprocess.run(command, shell=True, check=True, timeout=30)
                except subprocess.CalledProcessError as e:
                    # Log but continue with other rollback operations
                    pass
            
            return True
            
        except Exception as e:
            raise RollbackError(
                f"Snapshot rollback failed: {str(e)}",
                rollback_point=snapshot_id
            )
    
    def _execute_rollback_action(self, action: RollbackAction):
        """Execute a single rollback action."""
        try:
            if action.action_type == "file_restore":
                self.restore_file(
                    action.data["original_path"],
                    action.data["backup_path"]
                )
            elif action.action_type == "command":
                subprocess.run(
                    action.data["command"],
                    shell=True,
                    check=True,
                    timeout=60
                )
            # Add other action types as needed
            
            action.executed = True
            
        except Exception as e:
            raise RollbackError(
                f"Rollback action failed: {action.description}: {str(e)}",
                rollback_point=action.action_id
            )
    
    def _sort_actions_for_rollback(self, actions: List[RollbackAction]) -> List[RollbackAction]:
        """Sort actions for rollback execution considering dependencies."""
        # Simple topological sort for dependencies
        sorted_actions = []
        remaining_actions = actions.copy()
        
        while remaining_actions:
            # Find actions with no unmet dependencies
            ready_actions = [
                action for action in remaining_actions
                if all(
                    dep_id in [a.action_id for a in sorted_actions]
                    for dep_id in action.dependencies
                )
            ]
            
            if not ready_actions:
                # Break circular dependencies by taking any remaining action
                ready_actions = [remaining_actions[0]]
            
            # Add ready actions to sorted list
            for action in ready_actions:
                sorted_actions.append(action)
                remaining_actions.remove(action)
        
        return sorted_actions
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get basic system information for snapshot metadata."""
        import platform
        return {
            "system": platform.system(),
            "platform": platform.platform(),
            "python_version": platform.python_version(),
        }
    
    def _load_snapshots(self):
        """Load existing snapshots from disk."""
        if not self.backup_dir.exists():
            return
        
        for snapshot_file in self.backup_dir.glob("*.json"):
            try:
                with open(snapshot_file, 'r') as f:
                    snapshot_data = json.load(f)
                    snapshot = StateSnapshot(**snapshot_data)
                    self.snapshots[snapshot.snapshot_id] = snapshot
            except Exception:
                # Skip corrupted snapshot files
                pass
    
    def _save_snapshot(self, snapshot: StateSnapshot):
        """Save snapshot to disk."""
        snapshot_file = self.backup_dir / f"{snapshot.snapshot_id}.json"
        try:
            with open(snapshot_file, 'w') as f:
                json.dump(snapshot.to_dict(), f, indent=2)
        except Exception as e:
            raise RollbackError(f"Failed to save snapshot: {str(e)}")
    
    def cleanup_old_snapshots(self, keep_count: int = 10):
        """Clean up old snapshots, keeping only the most recent ones."""
        if len(self.snapshots) <= keep_count:
            return
        
        # Sort by timestamp and keep most recent
        sorted_snapshots = sorted(
            self.snapshots.items(),
            key=lambda x: x[1].timestamp,
            reverse=True
        )
        
        snapshots_to_remove = sorted_snapshots[keep_count:]
        
        for snapshot_id, snapshot in snapshots_to_remove:
            try:
                # Remove snapshot directory
                snapshot_dir = self.backup_dir / snapshot_id
                if snapshot_dir.exists():
                    shutil.rmtree(snapshot_dir)
                
                # Remove snapshot file
                snapshot_file = self.backup_dir / f"{snapshot_id}.json"
                if snapshot_file.exists():
                    snapshot_file.unlink()
                
                # Remove from memory
                del self.snapshots[snapshot_id]
                
            except Exception:
                # Continue cleanup even if one snapshot fails
                pass
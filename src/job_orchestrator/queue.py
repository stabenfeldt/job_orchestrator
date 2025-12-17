"""Core JobQueue implementation using graphlib for topological sorting."""

import subprocess
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from typing import Any, Optional

import yaml

from job_orchestrator.exceptions import CircularDependencyError, MissingDependencyError


class Job:
    """Represents a single job with dependencies and optional run command."""

    def __init__(
        self,
        name: str,
        dependencies: Optional[list[str]] = None,
        run: Optional[str] = None,
        priority: int = 0,
    ) -> None:
        """Initialize a job.

        Args:
            name: Unique identifier for the job
            dependencies: List of job names that must complete before this job
            run: Optional shell command to execute
            priority: Priority value (higher numbers execute first, default 0)
        """
        self.name = name
        self.dependencies = dependencies or []
        self.run = run
        self.priority = priority

    def execute(self) -> int:
        """Execute the job's run command if present.

        Returns:
            Exit code (0 for success, non-zero for failure, -1 if no command)
        """
        if not self.run:
            return -1

        print(f"[{self.name}] Starting...")
        try:
            result = subprocess.run(
                self.run,
                shell=True,
                capture_output=False,
                text=True,
                check=False,
            )
            if result.returncode == 0:
                print(f"[{self.name}] ✓ Completed successfully")
            else:
                print(f"[{self.name}] ✗ Failed with exit code {result.returncode}")
            return result.returncode
        except Exception as e:
            print(f"[{self.name}] ✗ Error: {e}")
            return 1


class JobQueue:
    """A dependency-aware job queue using topological sorting.

    Uses Python's standard library graphlib.TopologicalSorter for
    efficient and reliable dependency resolution.
    """

    def __init__(self) -> None:
        """Initialize an empty job queue."""
        self._jobs: dict[str, Job] = {}

    def add_job(
        self,
        name: str,
        dependencies: Optional[list[str]] = None,
        run: Optional[str] = None,
        priority: int = 0,
    ) -> None:
        """Add a job to the queue.

        Args:
            name: Unique identifier for the job
            dependencies: List of job names that must complete before this job
            run: Optional shell command to execute
            priority: Priority value (higher numbers execute first, default 0)

        Raises:
            ValueError: If job already exists
        """
        if name in self._jobs:
            raise ValueError(f"Job '{name}' already exists")

        self._jobs[name] = Job(name, dependencies, run, priority)

    def get_execution_order(self) -> list[str]:
        """Calculate and return a valid execution order for all jobs.

        Uses graphlib.TopologicalSorter for dependency resolution.
        Jobs with higher priority execute first when dependencies allow.

        Returns:
            List of job names in valid execution order

        Raises:
            MissingDependencyError: If a dependency references a non-existent job
            CircularDependencyError: If circular dependencies are detected
        """
        self._validate_dependencies()

        # Build dependency graph for topological sorting
        graph: dict[str, list[str]] = {
            name: job.dependencies for name, job in self._jobs.items()
        }

        try:
            sorter = TopologicalSorter(graph)
            # Get the base topological order
            base_order = list(sorter.static_order())

            # Sort by priority (higher first) while maintaining topo order
            return self._apply_priority_sort(base_order)
        except CycleError as e:
            raise CircularDependencyError(
                "Circular dependency detected in job graph"
            ) from e

    def _apply_priority_sort(self, topo_order: list[str]) -> list[str]:
        """Apply priority-based sorting while respecting dependencies.

        Args:
            topo_order: Base topological order from graphlib

        Returns:
            Priority-sorted order that respects dependencies
        """
        # Build a set of all dependencies for each job (transitive closure)
        all_deps: dict[str, set[str]] = {}
        for job_name in self._jobs:
            all_deps[job_name] = self._get_all_dependencies(job_name)

        # Sort jobs: higher priority first, but only swap if no dependency conflict
        result: list[str] = []
        remaining = list(topo_order)

        while remaining:
            # Find all jobs that can be added (their deps are already in result)
            ready: list[str] = [
                job for job in remaining if all_deps[job].issubset(set(result))
            ]

            # Among ready jobs, pick the one with highest priority
            if ready:
                ready.sort(key=lambda j: self._jobs[j].priority, reverse=True)
                next_job = ready[0]
                result.append(next_job)
                remaining.remove(next_job)
            else:
                # Should not happen if topo_order is valid
                break

        return result

    def _get_all_dependencies(self, job_name: str) -> set[str]:
        """Get all transitive dependencies of a job.

        Args:
            job_name: Name of the job

        Returns:
            Set of all job names that this job depends on (directly or indirectly)
        """
        deps: set[str] = set()
        to_process = list(self._jobs[job_name].dependencies)

        while to_process:
            dep = to_process.pop()
            if dep not in deps:
                deps.add(dep)
                to_process.extend(self._jobs[dep].dependencies)

        return deps

    def execute(self, stop_on_failure: bool = True) -> bool:
        """Execute all jobs in dependency order.

        Args:
            stop_on_failure: If True, stop execution on first failure

        Returns:
            True if all jobs succeeded, False otherwise
        """
        order = self.get_execution_order()

        print(f"Executing {len(order)} jobs in order...")
        print("=" * 60)

        all_success = True
        for job_name in order:
            job = self._jobs[job_name]
            exit_code = job.execute()

            if exit_code == -1:
                print(f"[{job_name}] (no command to execute)")
            elif exit_code != 0:
                all_success = False
                if stop_on_failure:
                    print(f"\n✗ Execution stopped due to failure in '{job_name}'")
                    return False

        print("=" * 60)
        if all_success:
            print("✓ All jobs completed successfully")
        else:
            print("✗ Some jobs failed")

        return all_success

    def _validate_dependencies(self) -> None:
        """Validate that all dependencies reference existing jobs.

        Raises:
            MissingDependencyError: If a dependency references a non-existent job
        """
        all_jobs: set[str] = set(self._jobs.keys())

        for job_name, job in self._jobs.items():
            for dep in job.dependencies:
                if dep not in all_jobs:
                    raise MissingDependencyError(
                        f"Job '{job_name}' depends on non-existent job '{dep}'"
                    )

    @classmethod
    def from_yaml(cls, filepath: str) -> "JobQueue":
        """Create a JobQueue from a YAML file.

        Args:
            filepath: Path to YAML file containing job definitions

        Returns:
            JobQueue instance populated with jobs from file

        Raises:
            FileNotFoundError: If YAML file does not exist
            yaml.YAMLError: If YAML file is invalid
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"YAML file not found: {filepath}")

        with open(path) as f:
            data: dict[str, Any] = yaml.safe_load(f)

        if not isinstance(data, dict):
            raise ValueError("YAML file must contain a dictionary of jobs")

        queue = cls()

        for job_name, job_data in data.items():
            dependencies: list[str] = []
            run_command: Optional[str] = None
            priority: int = 0

            if job_data and isinstance(job_data, dict):
                deps = job_data.get("dependencies", [])
                if deps:
                    dependencies = deps if isinstance(deps, list) else [deps]

                run_command = job_data.get("run")
                priority = job_data.get("priority", 0)

            queue.add_job(job_name, dependencies, run_command, priority)

        return queue

    def __repr__(self) -> str:
        """Return string representation of JobQueue."""
        return f"JobQueue(jobs={len(self._jobs)})"

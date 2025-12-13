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
    ) -> None:
        """Initialize a job.

        Args:
            name: Unique identifier for the job
            dependencies: List of job names that must complete before this job
            run: Optional shell command to execute
        """
        self.name = name
        self.dependencies = dependencies or []
        self.run = run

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
    ) -> None:
        """Add a job to the queue.

        Args:
            name: Unique identifier for the job
            dependencies: List of job names that must complete before this job
            run: Optional shell command to execute

        Raises:
            ValueError: If job already exists
        """
        if name in self._jobs:
            raise ValueError(f"Job '{name}' already exists")

        self._jobs[name] = Job(name, dependencies, run)

    def get_execution_order(self) -> list[str]:
        """Calculate and return a valid execution order for all jobs.

        Uses graphlib.TopologicalSorter for dependency resolution.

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
            return list(sorter.static_order())
        except CycleError as e:
            raise CircularDependencyError(
                "Circular dependency detected in job graph"
            ) from e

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

            if job_data and isinstance(job_data, dict):
                deps = job_data.get("dependencies", [])
                if deps:
                    dependencies = deps if isinstance(deps, list) else [deps]

                run_command = job_data.get("run")

            queue.add_job(job_name, dependencies, run_command)

        return queue

    def __repr__(self) -> str:
        """Return string representation of JobQueue."""
        return f"JobQueue(jobs={len(self._jobs)})"

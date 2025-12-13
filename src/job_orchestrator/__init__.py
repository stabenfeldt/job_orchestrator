"""JobQueue - A dependency-aware job scheduling library."""

__version__ = "0.1.0"

from job_orchestrator.exceptions import (
    CircularDependencyError,
    JobQueueError,
    MissingDependencyError,
)
from job_orchestrator.queue import JobQueue

__all__ = [
    "JobQueue",
    "CircularDependencyError",
    "MissingDependencyError",
    "JobQueueError",
]

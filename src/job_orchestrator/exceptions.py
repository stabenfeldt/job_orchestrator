"""Custom exceptions for JobQueue."""


class JobQueueError(Exception):
    """Base exception for JobQueue errors."""

    pass


class CircularDependencyError(JobQueueError):
    """Raised when a circular dependency is detected."""

    pass


class MissingDependencyError(JobQueueError):
    """Raised when a referenced dependency does not exist."""

    pass

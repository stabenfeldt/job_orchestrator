#!/usr/bin/env python3
"""Quick demo script showcasing JobQueue functionality."""

import tempfile
from pathlib import Path

from job_orchestrator import CircularDependencyError, JobQueue, MissingDependencyError


def demo_basic_usage():
    """Demonstrate basic JobQueue usage."""
    print("=" * 60)
    print("Demo 1: Basic Usage - Execution Order")
    print("=" * 60)

    queue = JobQueue()
    queue.add_job("compile", run="echo 'Compiling...'")
    queue.add_job("test", dependencies=["compile"], run="echo 'Testing...'")
    queue.add_job("package", dependencies=["test"], run="echo 'Packaging...'")
    queue.add_job("deploy", dependencies=["package"], run="echo 'Deploying...'")

    order = queue.get_execution_order()
    print(f"Execution order: {' -> '.join(order)}\n")


def demo_execution():
    """Demonstrate job execution."""
    print("=" * 60)
    print("Demo 2: Job Execution with Shell Commands")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as tmpdir:
        output_file = Path(tmpdir) / "build.log"

        queue = JobQueue()
        queue.add_job("clean", run=f"echo 'Cleaning...' > {output_file}")
        queue.add_job(
            "build", dependencies=["clean"], run=f"echo 'Building...' >> {output_file}"
        )
        queue.add_job(
            "test", dependencies=["build"], run=f"echo 'Testing...' >> {output_file}"
        )

        print("Executing jobs...")
        success = queue.execute()

        print(f"\nExecution {'succeeded' if success else 'failed'}")
        print(f"Build log contents:")
        print(Path(output_file).read_text())


def demo_complex_graph():
    """Demonstrate complex dependency graph."""
    print("=" * 60)
    print("Demo 3: Complex Dependency Graph")
    print("=" * 60)

    queue = JobQueue()
    queue.add_job("job_a")
    queue.add_job("foo")
    queue.add_job("job_d")
    queue.add_job("job_c_2")
    queue.add_job("job_b", dependencies=["foo"])
    queue.add_job("job_c", dependencies=["job_b", "job_d"])
    queue.add_job("job_e", dependencies=["job_b", "foo", "job_a"])

    order = queue.get_execution_order()
    print(f"Jobs: {list(queue._jobs.keys())}")
    print(f"Execution order: {order}\n")


def demo_yaml_loading():
    """Demonstrate loading from YAML file."""
    print("=" * 60)
    print("Demo 4: Loading and Executing from YAML")
    print("=" * 60)

    queue = JobQueue.from_yaml("examples/jobs.yaml")
    order = queue.get_execution_order()
    print(f"Loaded {len(queue._jobs)} jobs from YAML")
    print(f"Execution order: {order}")
    print("\nExecuting backup workflow...")
    queue.execute()
    print()


def demo_error_handling():
    """Demonstrate error handling."""
    print("=" * 60)
    print("Demo 5: Error Handling")
    print("=" * 60)

    # Missing dependency
    print("Testing missing dependency detection...")
    try:
        queue = JobQueue()
        queue.add_job("job_a", dependencies=["nonexistent"])
        queue.get_execution_order()
    except MissingDependencyError as e:
        print(f"✓ Caught expected error: {e}")

    # Circular dependency
    print("\nTesting circular dependency detection...")
    try:
        queue = JobQueue()
        queue.add_job("job_a", dependencies=["job_b"])
        queue.add_job("job_b", dependencies=["job_a"])
        queue.get_execution_order()
    except CircularDependencyError as e:
        print(f"✓ Caught expected error: {e}")

    # Failed execution
    print("\nTesting failed job execution...")
    queue = JobQueue()
    queue.add_job("will_fail", run="exit 1")
    success = queue.execute()
    print(f"✓ Execution returned: {success} (expected False)")

    print()


if __name__ == "__main__":
    demo_basic_usage()
    demo_execution()
    demo_complex_graph()
    demo_yaml_loading()
    demo_error_handling()

    print("=" * 60)
    print("All demos completed successfully!")
    print("=" * 60)

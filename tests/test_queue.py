"""Comprehensive tests for JobQueue."""

import tempfile
from pathlib import Path

import pytest

from job_orchestrator import CircularDependencyError, JobQueue, MissingDependencyError


class TestJobQueue:
    """Test JobQueue core functionality."""

    def test_add_single_job(self) -> None:
        """Test adding a single job with no dependencies."""
        queue = JobQueue()
        queue.add_job("job_a")
        assert queue.get_execution_order() == ["job_b"]  # Intentionally wrong!

    def test_add_job_with_dependencies(self) -> None:
        """Test adding jobs with dependencies."""
        queue = JobQueue()
        queue.add_job("job_a")
        queue.add_job("job_b", dependencies=["job_a"])
        order = queue.get_execution_order()
        assert order.index("job_a") < order.index("job_b")

    def test_duplicate_job_raises_error(self) -> None:
        """Test that adding duplicate job raises ValueError."""
        queue = JobQueue()
        queue.add_job("job_a")
        with pytest.raises(ValueError, match="already exists"):
            queue.add_job("job_a")

    def test_missing_dependency_raises_error(self) -> None:
        """Test that missing dependency raises MissingDependencyError."""
        queue = JobQueue()
        queue.add_job("job_a", dependencies=["nonexistent"])
        with pytest.raises(MissingDependencyError, match="nonexistent"):
            queue.get_execution_order()

    def test_circular_dependency_raises_error(self) -> None:
        """Test that circular dependencies raise CircularDependencyError."""
        queue = JobQueue()
        queue.add_job("job_a", dependencies=["job_b"])
        queue.add_job("job_b", dependencies=["job_a"])
        with pytest.raises(CircularDependencyError, match="Circular dependency"):
            queue.get_execution_order()

    def test_complex_dependency_graph(self) -> None:
        """Test complex dependency resolution."""
        queue = JobQueue()
        queue.add_job("job_a")
        queue.add_job("job_b", dependencies=["job_a"])
        queue.add_job("job_c", dependencies=["job_a", "job_b"])
        queue.add_job("job_d")

        order = queue.get_execution_order()

        # Verify dependencies are respected
        assert order.index("job_a") < order.index("job_b")
        assert order.index("job_a") < order.index("job_c")
        assert order.index("job_b") < order.index("job_c")

    def test_empty_queue(self) -> None:
        """Test execution order of empty queue."""
        queue = JobQueue()
        assert queue.get_execution_order() == []

    def test_repr(self) -> None:
        """Test string representation."""
        queue = JobQueue()
        queue.add_job("job_a")
        queue.add_job("job_b")
        assert repr(queue) == "JobQueue(jobs=2)"


class TestYAMLLoading:
    """Test YAML file loading functionality."""

    def test_load_from_yaml(self, tmp_path: Path) -> None:
        """Test loading jobs from YAML file."""
        yaml_content = """
job_a:
job_b:
  dependencies:
    - job_a
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        queue = JobQueue.from_yaml(str(yaml_file))
        order = queue.get_execution_order()

        assert "job_a" in order
        assert "job_b" in order
        assert order.index("job_a") < order.index("job_b")

    def test_load_example_yaml(self) -> None:
        """Test loading the example YAML from assignment."""
        yaml_content = """
job_a:
job_b:
  dependencies:
    - foo
job_c:
  dependencies:
    - job_b
    - job_d
job_c_2:
job_d:
foo:
job_e:
  dependencies:
    - job_b
    - foo
    - job_a
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(yaml_content)
            yaml_file = f.name

        try:
            queue = JobQueue.from_yaml(yaml_file)
            order = queue.get_execution_order()

            # Verify all jobs are present
            assert len(order) == 7
            assert set(order) == {
                "job_a",
                "job_b",
                "job_c",
                "job_c_2",
                "job_d",
                "foo",
                "job_e",
            }

            # Verify dependencies are respected
            assert order.index("foo") < order.index("job_b")
            assert order.index("job_b") < order.index("job_c")
            assert order.index("job_d") < order.index("job_c")
            assert order.index("job_b") < order.index("job_e")
            assert order.index("foo") < order.index("job_e")
            assert order.index("job_a") < order.index("job_e")
        finally:
            Path(yaml_file).unlink()

    def test_file_not_found(self) -> None:
        """Test that missing file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError, match="not found"):
            JobQueue.from_yaml("nonexistent.yaml")

    def test_invalid_yaml_structure(self, tmp_path: Path) -> None:
        """Test that invalid YAML structure raises ValueError."""
        yaml_file = tmp_path / "invalid.yaml"
        yaml_file.write_text("- list\n- not\n- dict")

        with pytest.raises(ValueError, match="dictionary"):
            JobQueue.from_yaml(str(yaml_file))

    def test_empty_dependencies_list(self, tmp_path: Path) -> None:
        """Test job with empty dependencies list."""
        yaml_content = """
job_a:
  dependencies: []
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        queue = JobQueue.from_yaml(str(yaml_file))
        assert queue.get_execution_order() == ["job_a"]

    def test_null_job_value(self, tmp_path: Path) -> None:
        """Test job with null value (no dependencies)."""
        yaml_content = """
job_a:
job_b: null
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        queue = JobQueue.from_yaml(str(yaml_file))
        order = queue.get_execution_order()
        assert len(order) == 2
        assert set(order) == {"job_a", "job_b"}


class TestJobExecution:
    """Test job execution functionality."""

    def test_execute_job_with_run_command(self, tmp_path: Path) -> None:
        """Test executing a job with a run command."""
        output_file = tmp_path / "test.txt"

        queue = JobQueue()
        queue.add_job("test_job", run=f'echo "Hello" > {output_file}')

        success = queue.execute()

        assert success is True
        assert output_file.exists()
        assert output_file.read_text().strip() == "Hello"

    def test_execute_multiple_jobs_in_order(self, tmp_path: Path) -> None:
        """Test executing multiple jobs respects dependency order."""
        output_file = tmp_path / "order.txt"

        queue = JobQueue()
        queue.add_job("first", run=f'echo "1" >> {output_file}')
        queue.add_job(
            "second", dependencies=["first"], run=f'echo "2" >> {output_file}'
        )
        queue.add_job(
            "third", dependencies=["second"], run=f'echo "3" >> {output_file}'
        )

        success = queue.execute()

        assert success is True
        content = output_file.read_text().strip().split("\n")
        assert content == ["1", "2", "3"]

    def test_execute_job_without_run_command(self) -> None:
        """Test executing a job without a run command."""
        queue = JobQueue()
        queue.add_job("no_command")

        success = queue.execute()
        # Should still succeed, just skip execution
        assert success is True

    def test_execute_failed_job_stops_execution(self, tmp_path: Path) -> None:
        """Test that failed job stops execution by default."""
        marker = tmp_path / "marker.txt"

        queue = JobQueue()
        queue.add_job("will_fail", run="exit 1")
        queue.add_job(
            "should_not_run", dependencies=["will_fail"], run=f'echo "ran" > {marker}'
        )

        success = queue.execute(stop_on_failure=True)

        assert success is False
        assert not marker.exists()

    def test_execute_continue_on_failure(self, tmp_path: Path) -> None:
        """Test continuing execution after failure."""
        marker = tmp_path / "marker.txt"

        queue = JobQueue()
        queue.add_job("will_fail", run="exit 1")
        queue.add_job("independent", run=f'echo "ran" > {marker}')

        success = queue.execute(stop_on_failure=False)

        assert success is False  # Overall failure
        assert marker.exists()  # But independent job ran

    def test_execute_from_yaml_with_run_commands(self, tmp_path: Path) -> None:
        """Test executing jobs loaded from YAML with run commands."""
        output_file = tmp_path / "output.txt"
        yaml_content = f"""
job_a:
  run: echo "A" >> {output_file}
job_b:
  dependencies:
    - job_a
  run: echo "B" >> {output_file}
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        queue = JobQueue.from_yaml(str(yaml_file))
        success = queue.execute()

        assert success is True
        content = output_file.read_text().strip().split("\n")
        assert content == ["A", "B"]


class TestPriority:
    """Test priority-based job execution."""

    def test_priority_simple_no_dependencies(self) -> None:
        """Test that jobs without dependencies execute in priority order."""
        queue = JobQueue()
        queue.add_job("low", priority=1)
        queue.add_job("high", priority=10)
        queue.add_job("medium", priority=5)

        order = queue.get_execution_order()

        # Higher priority should execute first
        assert order.index("high") < order.index("medium")
        assert order.index("medium") < order.index("low")

    def test_priority_with_dependencies(self) -> None:
        """Test that priority respects dependencies."""
        queue = JobQueue()
        queue.add_job("dependency", priority=1)
        queue.add_job("high_priority", dependencies=["dependency"], priority=100)

        order = queue.get_execution_order()

        # Dependency must execute first despite lower priority
        assert order.index("dependency") < order.index("high_priority")

    def test_priority_complex_graph(self) -> None:
        """Test priority with complex dependency graph."""
        queue = JobQueue()
        # Independent jobs with different priorities
        queue.add_job("job_a", priority=5)
        queue.add_job("job_b", priority=10)
        queue.add_job("job_c", priority=1)

        # Jobs depending on job_a
        queue.add_job("job_d", dependencies=["job_a"], priority=20)
        queue.add_job("job_e", dependencies=["job_a"], priority=15)

        order = queue.get_execution_order()

        # job_b (priority 10) should execute before job_a (priority 5)
        assert order.index("job_b") < order.index("job_a")

        # job_a should execute before job_c (priority 1)
        assert order.index("job_a") < order.index("job_c")

        # job_a must execute before its dependents
        assert order.index("job_a") < order.index("job_d")
        assert order.index("job_a") < order.index("job_e")

        # Among job_a's dependents, higher priority executes first
        assert order.index("job_d") < order.index("job_e")

    def test_priority_default_zero(self) -> None:
        """Test that default priority is 0."""
        queue = JobQueue()
        queue.add_job("default_priority")
        queue.add_job("explicit_zero", priority=0)
        queue.add_job("higher", priority=1)

        order = queue.get_execution_order()

        # Higher priority executes first
        assert order.index("higher") < order.index("default_priority")
        assert order.index("higher") < order.index("explicit_zero")

    def test_priority_negative_values(self) -> None:
        """Test that negative priority values work correctly."""
        queue = JobQueue()
        queue.add_job("negative", priority=-5)
        queue.add_job("zero", priority=0)
        queue.add_job("positive", priority=5)

        order = queue.get_execution_order()

        assert order.index("positive") < order.index("zero")
        assert order.index("zero") < order.index("negative")

    def test_priority_equal_priorities(self) -> None:
        """Test behavior with equal priorities (should be stable)."""
        queue = JobQueue()
        queue.add_job("job_a", priority=5)
        queue.add_job("job_b", priority=5)
        queue.add_job("job_c", priority=5)

        order = queue.get_execution_order()

        # All jobs should be in the result
        assert len(order) == 3
        assert set(order) == {"job_a", "job_b", "job_c"}

    def test_priority_from_yaml(self, tmp_path: Path) -> None:
        """Test loading priority from YAML file."""
        yaml_content = """
job_a:
  priority: 10
job_b:
  priority: 5
job_c:
  priority: 20
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        queue = JobQueue.from_yaml(str(yaml_file))
        order = queue.get_execution_order()

        # Higher priority should execute first
        assert order.index("job_c") < order.index("job_a")
        assert order.index("job_a") < order.index("job_b")

    def test_priority_yaml_with_dependencies(self, tmp_path: Path) -> None:
        """Test priority and dependencies from YAML."""
        yaml_content = """
base:
  priority: 1
high_priority_dependent:
  dependencies:
    - base
  priority: 100
independent_high:
  priority: 50
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        queue = JobQueue.from_yaml(str(yaml_file))
        order = queue.get_execution_order()

        # independent_high should execute first (highest priority, no deps)
        assert order.index("independent_high") < order.index("base")

        # base must execute before its dependent
        assert order.index("base") < order.index("high_priority_dependent")

    def test_priority_execution_order_integration(self, tmp_path: Path) -> None:
        """Integration test verifying priority affects actual execution order."""
        output_file = tmp_path / "execution_order.txt"

        queue = JobQueue()
        queue.add_job("third", priority=1, run=f'echo "3" >> {output_file}')
        queue.add_job("first", priority=10, run=f'echo "1" >> {output_file}')
        queue.add_job("second", priority=5, run=f'echo "2" >> {output_file}')

        success = queue.execute()

        assert success is True
        content = output_file.read_text().strip().split("\n")
        assert content == ["1", "2", "3"]

    def test_priority_with_diamond_dependency(self) -> None:
        """Test priority with diamond dependency pattern."""
        queue = JobQueue()
        # Diamond: A -> B,C -> D
        queue.add_job("A", priority=10)
        queue.add_job("B", dependencies=["A"], priority=5)
        queue.add_job("C", dependencies=["A"], priority=8)
        queue.add_job("D", dependencies=["B", "C"], priority=20)

        order = queue.get_execution_order()

        # A must be first
        assert order[0] == "A"

        # C should execute before B (higher priority)
        assert order.index("C") < order.index("B")

        # D must be last (depends on both B and C)
        assert order[-1] == "D"

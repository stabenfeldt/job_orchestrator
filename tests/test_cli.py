"""Tests for CLI functionality."""

import subprocess
import sys
from pathlib import Path


class TestCLI:
    """Test command-line interface."""

    def test_cli_with_valid_yaml(self, tmp_path: Path) -> None:
        """Test CLI with valid YAML file."""
        yaml_content = """
job_a:
job_b:
  dependencies:
    - job_a
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", str(yaml_file)],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        lines = result.stdout.strip().split("\n")
        assert "job_a" in lines
        assert "job_b" in lines
        assert lines.index("job_a") < lines.index("job_b")

    def test_cli_with_output_file(self, tmp_path: Path) -> None:
        """Test CLI with output file option."""
        yaml_content = """
job_a:
job_b:
  dependencies:
    - job_a
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        output_file = tmp_path / "output.txt"

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "job_orchestrator.cli",
                str(yaml_file),
                "-o",
                str(output_file),
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert output_file.exists()

        content = output_file.read_text().strip().split("\n")
        assert "job_a" in content
        assert "job_b" in content

    def test_cli_with_verbose(self, tmp_path: Path) -> None:
        """Test CLI with verbose flag."""
        yaml_content = "job_a:"
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", str(yaml_file), "-v"],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert "Loading jobs" in result.stderr

    def test_cli_missing_file(self) -> None:
        """Test CLI with missing file."""
        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", "nonexistent.yaml"],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 1
        assert "not found" in result.stderr.lower()

    def test_cli_circular_dependency(self, tmp_path: Path) -> None:
        """Test CLI with circular dependency."""
        yaml_content = """
job_a:
  dependencies:
    - job_b
job_b:
  dependencies:
    - job_a
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", str(yaml_file)],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 1
        assert "circular" in result.stderr.lower()

    def test_cli_missing_dependency(self, tmp_path: Path) -> None:
        """Test CLI with missing dependency."""
        yaml_content = """
job_a:
  dependencies:
    - nonexistent
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", str(yaml_file)],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 1
        assert "non-existent" in result.stderr.lower()

    def test_cli_execute_mode(self, tmp_path: Path) -> None:
        """Test CLI execution mode."""
        output_file = tmp_path / "output.txt"
        yaml_content = f"""
job_a:
  run: echo "executed" > {output_file}
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", str(yaml_file), "--execute"],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert output_file.exists()
        assert "✓ All jobs completed successfully" in result.stdout

    def test_cli_execute_with_failure(self, tmp_path: Path) -> None:
        """Test CLI execution mode with failing job."""
        yaml_content = """
job_a:
  run: exit 1
"""
        yaml_file = tmp_path / "jobs.yaml"
        yaml_file.write_text(yaml_content)

        result = subprocess.run(
            [sys.executable, "-m", "job_orchestrator.cli", str(yaml_file), "--execute"],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 1
        assert "Failed with exit code 1" in result.stdout

"""Command-line interface for JobQueue."""

import argparse
import sys
from pathlib import Path

from job_orchestrator import JobQueue
from job_orchestrator.exceptions import JobQueueError


def main() -> int:
    """Main entry point for CLI.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    parser = argparse.ArgumentParser(
        description="Resolve job execution order from YAML dependency file"
    )
    parser.add_argument(
        "yaml_file",
        type=str,
        help="Path to YAML file containing job definitions",
    )
    parser.add_argument(
        "-e",
        "--execute",
        action="store_true",
        help="Execute jobs instead of just showing order",
    )
    parser.add_argument(
        "--continue-on-failure",
        action="store_true",
        help="Continue executing jobs even if one fails",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        help="Output file (default: stdout, only for non-execute mode)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    try:
        if args.verbose:
            print(f"Loading jobs from {args.yaml_file}...", file=sys.stderr)

        queue = JobQueue.from_yaml(args.yaml_file)

        if args.verbose:
            print(
                f"Resolving execution order for {len(queue._jobs)} jobs...",
                file=sys.stderr,
            )

        if args.execute:
            # Execute mode
            if args.output:
                print("Warning: --output ignored in execute mode", file=sys.stderr)

            success = queue.execute(stop_on_failure=not args.continue_on_failure)
            return 0 if success else 1
        else:
            # Show order mode
            order = queue.get_execution_order()
            output = "\n".join(order)

            if args.output:
                Path(args.output).write_text(output + "\n")
                if args.verbose:
                    print(f"Execution order written to {args.output}", file=sys.stderr)
            else:
                print(output)

            return 0

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except JobQueueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

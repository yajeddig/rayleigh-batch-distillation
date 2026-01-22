"""Command-line interface for Rayleigh distillation simulator."""

import argparse
import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Rayleigh Batch Distillation Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  rayleigh run config/default.yaml -o results.csv
  rayleigh run config/default.yaml --plot
  rayleigh app
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run simulation")
    run_parser.add_argument(
        "config",
        type=Path,
        help="Path to YAML configuration file",
    )
    run_parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Output CSV file path",
    )
    run_parser.add_argument(
        "--plot",
        action="store_true",
        help="Show plots after simulation",
    )

    # App command
    subparsers.add_parser("app", help="Launch Streamlit web interface")

    args = parser.parse_args()

    if args.command == "run":
        return run_simulation(args.config, args.output, args.plot)
    elif args.command == "app":
        return run_app()
    else:
        parser.print_help()
        return 0


def run_simulation(config_path: Path, output_path: Path | None, show_plot: bool) -> int:
    """Run a simulation from config file."""
    from rayleigh.config import load_config
    from rayleigh.wrapper import RayleighSimulator

    print(f"Loading configuration from {config_path}...")
    config = load_config(config_path)

    print(f"Running simulation (t_final={config.t_final}s)...")
    simulator = RayleighSimulator()
    results = simulator.run(config)

    print(f"Simulation complete. Final time: {results.final_time:.1f}s")

    if output_path:
        results.to_csv(output_path)
        print(f"Results saved to {output_path}")

    if show_plot:
        _show_plots(results)

    return 0


def _show_plots(results) -> None:  # noqa: ANN001
    """Display matplotlib plots of results."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed. Run: uv pip install matplotlib")
        return

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    # Temperature
    axes[0, 0].plot(results.time, results.temperature)
    axes[0, 0].set_xlabel("Time [s]")
    axes[0, 0].set_ylabel("Temperature [K]")
    axes[0, 0].set_title("Temperature")
    axes[0, 0].grid(True)

    # Charge
    axes[0, 1].plot(results.time, results.charge)
    axes[0, 1].set_xlabel("Time [s]")
    axes[0, 1].set_ylabel("Charge [kmol]")
    axes[0, 1].set_title("Liquid Holdup")
    axes[0, 1].grid(True)

    # Liquid composition
    for i in range(results.config.nc):
        label = results.config.components[i].name if results.config.components else f"x{i+1}"
        axes[1, 0].plot(results.time, results.x[:, i], label=label)
    axes[1, 0].set_xlabel("Time [s]")
    axes[1, 0].set_ylabel("Mole fraction")
    axes[1, 0].set_title("Liquid Composition")
    axes[1, 0].legend()
    axes[1, 0].grid(True)

    # Vapor composition
    for i in range(results.config.nc):
        label = results.config.components[i].name if results.config.components else f"y{i+1}"
        axes[1, 1].plot(results.time, results.y[:, i], label=label)
    axes[1, 1].set_xlabel("Time [s]")
    axes[1, 1].set_ylabel("Mole fraction")
    axes[1, 1].set_title("Vapor Composition")
    axes[1, 1].legend()
    axes[1, 1].grid(True)

    plt.tight_layout()
    plt.show()


def run_app() -> int:
    """Launch Streamlit application."""
    app_path = Path(__file__).parent.parent.parent / "app" / "streamlit_app.py"

    if not app_path.exists():
        print(f"Streamlit app not found at {app_path}")
        return 1

    subprocess.run(["streamlit", "run", str(app_path)], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

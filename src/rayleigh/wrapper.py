"""Fortran wrapper for Rayleigh distillation simulator."""

import subprocess
import tempfile
from pathlib import Path

from rayleigh.config import SimulationConfig
from rayleigh.results import SimulationResults, parse_results


class RayleighSimulator:
    """Wrapper around Fortran distillation binary."""

    def __init__(self, fortran_binary: Path | str | None = None):
        """Initialize simulator.

        Args:
            fortran_binary: Path to compiled Fortran binary.
                           If None, looks in default location.
        """
        if fortran_binary is None:
            # Default: look relative to package
            root = Path(__file__).parent.parent.parent
            fortran_binary = root / "fortran" / "bin" / "distillation"

        self.binary = Path(fortran_binary)

        if not self.binary.exists():
            raise FileNotFoundError(
                f"Fortran binary not found at {self.binary}. "
                "Run 'make build' to compile."
            )

    def run(self, config: SimulationConfig) -> SimulationResults:
        """Run simulation with given configuration.

        Args:
            config: Simulation configuration

        Returns:
            SimulationResults object with trajectory data
        """
        # Create temporary directory for I/O
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)

            # Generate legacy X.txt input file
            input_file = tmppath / "X.txt"
            self._write_legacy_input(config, input_file)

            # Prepare stdin for interactive prompts
            # Choice 1: enthalpy model (1=ideal, 2=excess)
            enthalpy_choice = "1" if config.enthalpy_model == "ideal" else "2"
            # Choice 2: start mode (1=cold T=300K, 2=bubble point)
            start_choice = "1" if config.start_mode == "cold" else "2"
            stdin_input = f"{enthalpy_choice}\n{start_choice}\n"

            # Run Fortran binary
            result = subprocess.run(
                [str(self.binary)],
                cwd=tmppath,
                input=stdin_input,
                capture_output=True,
                text=True,
                timeout=60,  # 60s timeout
            )

            if result.returncode != 0:
                raise RuntimeError(
                    f"Simulation failed with code {result.returncode}:\n"
                    f"STDOUT:\n{result.stdout}\n"
                    f"STDERR:\n{result.stderr}"
                )

            # Parse results
            results_file = tmppath / "RESULTATS.xls"
            if not results_file.exists():
                raise RuntimeError(
                    f"Results file not created. Output:\n{result.stdout}"
                )

            return parse_results(results_file, config)

    def _write_legacy_input(self, config: SimulationConfig, path: Path) -> None:
        """Generate legacy X.txt format from config."""
        nc = config.nc
        components = config.components

        lines = [
            f"{nc}       Nombre de constituants",
            "",
        ]

        # Liquid mole fractions
        for i, x in enumerate(config.x0):
            lines.append(f"{x}    frac molaire LIQUIDE {components[i].name} {i+1}")

        # Vapor mole fractions (initially 0)
        for i in range(nc):
            lines.append(f"0       frac molaire GAZ {i+1}")

        lines.extend([
            "",
            f"{config.initial_charge_kmol}       CHARGE DU BOUILLEUR(KMOL)",
            "",
            f"{config.initial_temperature_K}     TEMPERATURE DU MELANGE K",
            f"{config.heat_duty_W:.1e}    PUISSANCE DU BOUILLEUR W",
            "",
            f"{config.pressure_Pa:.0f}  PRESSION Pa",
            "",
        ])

        # Boiling temperatures
        for i, comp in enumerate(components):
            lines.append(f"{comp.T_boiling_K}    T EBULLITION {i+1}")

        lines.append("")

        # Enthalpies of vaporization
        for i, comp in enumerate(components):
            lines.append(f"{comp.H_vap_J_kmol:.2E}    H VAP{i+1}")

        lines.append("")

        # Vapor heat capacities
        for i, comp in enumerate(components):
            lines.append(f"{comp.Cp_vap_J_kmol_K:.2E}    CP VAP{i+1}")

        lines.append("")

        # Liquid heat capacities
        for i, comp in enumerate(components):
            lines.append(f"{comp.Cp_liq_J_kmol_K:.2E}    CP LIQUIDE{i+1}")

        lines.append("")
        lines.append("COEFFICIENT PSAT")

        # Antoine coefficients (A, B, C rows)
        antoine_A = " ".join(str(c.antoine_A) for c in components)
        antoine_B = " ".join(str(c.antoine_B) for c in components)
        antoine_C = " ".join(str(c.antoine_C) for c in components)
        antoine_D = " ".join(str(c.antoine_D) for c in components)
        antoine_E = " ".join(str(int(c.antoine_E)) for c in components)

        lines.extend([antoine_A, antoine_B, antoine_C, antoine_D, antoine_E])

        lines.append("")
        lines.append("COEFFICIENT Cij")

        # NRTL C matrix
        if config.nrtl:
            for row in config.nrtl.C:
                lines.append(" ".join(str(v) for v in row))

        lines.append("")
        lines.append("COEFFICIENT ALPHAij")

        # NRTL alpha matrix
        if config.nrtl:
            for row in config.nrtl.alpha:
                lines.append(" ".join(str(v) for v in row))

        # Write file
        path.write_text("\n".join(lines))

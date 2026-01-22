"""Configuration management for Rayleigh distillation simulator."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml


@dataclass
class ComponentData:
    """Physical properties for a single component."""

    name: str
    T_boiling_K: float
    H_vap_J_kmol: float
    Cp_vap_J_kmol_K: float
    Cp_liq_J_kmol_K: float
    antoine_A: float
    antoine_B: float
    antoine_C: float
    antoine_D: float
    antoine_E: float


@dataclass
class NRTLParams:
    """NRTL binary interaction parameters."""

    C: list[list[float]]  # Cij matrix
    alpha: list[list[float]]  # Alpha matrix


@dataclass
class SimulationConfig:
    """Complete simulation configuration."""

    # Simulation parameters
    t_final: float = 1000.0
    dt_output: float = 1.0

    # Operating conditions
    pressure_Pa: float = 101325.0
    heat_duty_W: float = 40000.0
    initial_charge_kmol: float = 1.0
    initial_temperature_K: float = 300.0

    # Initial composition (mole fractions)
    x0: list[float] = field(default_factory=lambda: [0.2, 0.3, 0.5])

    # Model options
    enthalpy_model: Literal["ideal", "excess"] = "excess"
    start_mode: Literal["cold", "bubble"] = "cold"

    # Component data
    components: list[ComponentData] = field(default_factory=list)

    # NRTL parameters
    nrtl: NRTLParams | None = None

    @property
    def nc(self) -> int:
        """Number of components."""
        return len(self.x0)

    def validate(self) -> None:
        """Validate configuration."""
        # Check composition sums to 1
        if abs(sum(self.x0) - 1.0) > 1e-6:
            raise ValueError(f"Initial composition must sum to 1.0, got {sum(self.x0)}")

        # Check all fractions are positive
        if any(x < 0 for x in self.x0):
            raise ValueError("All mole fractions must be non-negative")

        # Check operating conditions
        if self.pressure_Pa <= 0:
            raise ValueError("Pressure must be positive")
        if self.heat_duty_W <= 0:
            raise ValueError("Heat duty must be positive")
        if self.initial_charge_kmol <= 0:
            raise ValueError("Initial charge must be positive")


def load_config(path: Path | str) -> SimulationConfig:
    """Load configuration from YAML file."""
    path = Path(path)

    with path.open() as f:
        data = yaml.safe_load(f)

    # Extract simulation params
    sim = data.get("simulation", {})
    ops = data.get("operating_conditions", {})
    init_comp = data.get("initial_composition", {})
    model_opts = data.get("model_options", {})

    # Build composition list
    x0 = [
        init_comp.get("chloroform", 0.2),
        init_comp.get("methanol", 0.3),
        init_comp.get("acetone", 0.5),
    ]

    # Build component data
    components = []
    for comp_data in data.get("components", []):
        antoine = comp_data.get("antoine", {})
        components.append(
            ComponentData(
                name=comp_data["name"],
                T_boiling_K=float(comp_data["T_boiling_K"]),
                H_vap_J_kmol=float(comp_data["H_vap_J_kmol"]),
                Cp_vap_J_kmol_K=float(comp_data["Cp_vap_J_kmol_K"]),
                Cp_liq_J_kmol_K=float(comp_data["Cp_liq_J_kmol_K"]),
                antoine_A=float(antoine["A"]),
                antoine_B=float(antoine["B"]),
                antoine_C=float(antoine["C"]),
                antoine_D=float(antoine["D"]),
                antoine_E=float(antoine["E"]),
            )
        )

    # Build NRTL params
    nrtl_data = data.get("nrtl", {})
    nrtl = NRTLParams(
        C=nrtl_data.get("C", []),
        alpha=nrtl_data.get("alpha", []),
    )

    # Determine start mode
    start_mode: Literal["cold", "bubble"] = "cold"
    if model_opts.get("start_mode") == "bubble":
        start_mode = "bubble"

    # Determine enthalpy model
    enthalpy_model: Literal["ideal", "excess"] = "excess"
    if model_opts.get("enthalpy_model") == "ideal":
        enthalpy_model = "ideal"

    config = SimulationConfig(
        t_final=sim.get("t_final", 1000.0),
        dt_output=sim.get("dt_output", 1.0),
        pressure_Pa=ops.get("pressure", 101325.0),
        heat_duty_W=ops.get("heat_duty", 40000.0),
        initial_charge_kmol=ops.get("initial_charge", 1.0),
        initial_temperature_K=ops.get("initial_temperature", 300.0),
        x0=x0,
        enthalpy_model=enthalpy_model,
        start_mode=start_mode,
        components=components,
        nrtl=nrtl,
    )

    config.validate()
    return config

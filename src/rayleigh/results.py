"""Results parsing and data structures."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import numpy as np

from rayleigh.config import SimulationConfig


@dataclass
class SimulationResults:
    """Container for simulation results."""

    # Raw DataFrame with all time series
    data: pd.DataFrame

    # Configuration used
    config: SimulationConfig

    # Metadata
    t_bubble: float | None = None
    final_time: float = 0.0

    @property
    def time(self) -> np.ndarray:
        """Time vector [s]."""
        return self.data["t"].values

    @property
    def temperature(self) -> np.ndarray:
        """Temperature trajectory [K]."""
        return self.data["T"].values

    @property
    def charge(self) -> np.ndarray:
        """Liquid holdup trajectory [kmol]."""
        return self.data["U"].values

    @property
    def x(self) -> np.ndarray:
        """Liquid mole fractions [nc x nt]."""
        cols = [c for c in self.data.columns if c.startswith("x")]
        return self.data[cols].values

    @property
    def y(self) -> np.ndarray:
        """Vapor mole fractions [nc x nt]."""
        cols = [c for c in self.data.columns if c.startswith("y")]
        return self.data[cols].values

    @property
    def vapor_flow(self) -> np.ndarray:
        """Vapor flowrate [kmol/s] if available."""
        if "V" in self.data.columns:
            return self.data["V"].values
        return np.zeros(len(self.data))

    def at_time(self, t: float) -> dict:
        """Get state at specific time (interpolated)."""
        idx = np.searchsorted(self.time, t)
        idx = min(idx, len(self.data) - 1)

        row = self.data.iloc[idx]
        nc = self.config.nc

        return {
            "t": row["t"],
            "T": row["T"],
            "U": row["U"],
            "x": [row[f"x{i+1}"] for i in range(nc)],
            "y": [row[f"y{i+1}"] for i in range(nc)],
            "V": row.get("V", 0.0),
        }

    def to_csv(self, path: Path | str) -> None:
        """Export results to CSV."""
        self.data.to_csv(path, index=False)


def parse_results(path: Path, config: SimulationConfig) -> SimulationResults:
    """Parse Fortran output file (tab-separated).

    The RESULTATS.xls file is actually TSV with columns:
    t, charge U, x1, x2, x3, y1, y2, y3, TEMPERATURE
    """
    # Read TSV file
    df = pd.read_csv(path, sep="\t", engine="python")

    # Clean column names (remove extra whitespace)
    df.columns = df.columns.str.strip()

    # Rename columns to standard names
    column_map = {
        "t": "t",
        "charge U": "U",
        "TEMPERATURE": "T",
    }

    # Handle x and y columns
    nc = config.nc
    for i in range(nc):
        column_map[f"x{i+1}"] = f"x{i+1}"
        column_map[f"y{i+1}"] = f"y{i+1}"

    # Apply renames where possible
    df = df.rename(columns=column_map)

    # Ensure required columns exist
    required = ["t", "U", "T"] + [f"x{i+1}" for i in range(nc)] + [f"y{i+1}" for i in range(nc)]

    for col in required:
        if col not in df.columns:
            # Try to find similar column
            for orig_col in df.columns:
                if col.lower() in orig_col.lower():
                    df = df.rename(columns={orig_col: col})
                    break

    # Convert to numeric
    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop NaN rows
    df = df.dropna()

    return SimulationResults(
        data=df,
        config=config,
        final_time=df["t"].max() if len(df) > 0 else 0.0,
    )

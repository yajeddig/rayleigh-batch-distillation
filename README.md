# 🧪 Rayleigh Batch Distillation Simulator

Interactive simulation of batch distillation using the Rayleigh model, with a modern Python/Streamlit interface wrapping a validated Fortran numerical core.

![Python](https://img.shields.io/badge/python-3.11+-blue)
![Fortran](https://img.shields.io/badge/fortran-90-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

## 🎯 Features

- **Scientific Core**: Validated Fortran 90 solver using D.I.S.Co (DAE integrator)
- **Thermodynamics**: NRTL activity coefficient model, γ-φ approach for VLE
- **Interactive UI**: Streamlit web app with real-time visualization
- **Ternary Diagrams**: Plotly-based interactive phase diagrams with azeotrope markers
- **Animated Synoptic**: Process visualization with time slider and play controls

## 📐 Model

The simulator solves the Rayleigh distillation equations for a single-stage batch still:

```
dU/dt = -V                           (total mass balance)
U·dx_i/dt = V·(y_i - x_i)           (component balance)  
U·dh/dt = Q - V·(h^V - h^L)         (energy balance)
y_i = K_i·x_i                        (VLE equilibrium)
```

**System**: Chloroform - Methanol - Acetone ternary mixture at atmospheric pressure.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- gfortran (GCC Fortran compiler)

### Installation

```bash
# Clone repository
git clone https://github.com/younes/rayleigh-distillation.git
cd rayleigh-distillation

# Build Fortran binary
make build

# Install Python package
uv pip install -e .

# Or with pip
pip install -e .
```

### Run the App

```bash
# Using make
make app

# Or directly
uv run streamlit run app/streamlit_app.py
```

Then open http://localhost:8501 in your browser.

### CLI Usage

```bash
# Run simulation from YAML config
rayleigh run config/default.yaml -o results.csv

# Run with plots
rayleigh run config/default.yaml --plot
```

## 📁 Project Structure

```
rayleigh-distillation/
├── app/
│   └── streamlit_app.py      # Web interface
├── config/
│   └── default.yaml          # Default configuration
├── data/
│   └── azeotropes.json       # Azeotrope data for visualization
├── fortran/
│   ├── src/                  # Fortran source files
│   ├── lib/                  # D.I.S.Co library
│   └── bin/                  # Compiled binary
├── src/rayleigh/
│   ├── __init__.py
│   ├── config.py             # YAML configuration loader
│   ├── wrapper.py            # Fortran wrapper
│   ├── results.py            # Results parsing
│   └── cli.py                # Command-line interface
├── tests/
├── Makefile
├── pyproject.toml
└── README.md
```

## ⚙️ Configuration

Edit `config/default.yaml` to customize simulation parameters:

```yaml
simulation:
  t_final: 1000.0      # Simulation time [s]
  dt_output: 1.0       # Output interval [s]

operating_conditions:
  pressure: 101325.0   # Pressure [Pa]
  heat_duty: 40000.0   # Heat duty [W]
  initial_charge: 1.0  # Initial charge [kmol]

initial_composition:
  chloroform: 0.20
  methanol: 0.30
  acetone: 0.50
```

## 🔧 Development

```bash
# Full setup (Fortran + Python dev dependencies)
make setup

# Run tests
make test

# Lint code
make lint

# Clean build artifacts
make clean
```

## 📚 Background

This project originated as an academic exercise at ENSGTI (École Nationale Supérieure en Génie des Technologies Industrielles), Pau, France, in 2017-2018.

**Original authors**: Clara Leroux & Younes Ajeddig  
**Supervisor**: Prof. Jean-Michel Reneaume

The Fortran core uses the D.I.S.Co integrator (Gear's BDF method) for solving the index-1 DAE system representing batch distillation dynamics.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- Prof. J.M. Reneaume for supervision and the D.I.S.Co solver
- ENSGTI for the educational framework
- The Streamlit and Plotly teams for excellent visualization tools

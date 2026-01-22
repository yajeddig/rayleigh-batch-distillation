```markdown
# CONTEXT & SPECIFICATIONS
## Rayleigh Batch Distillation Simulator — Portfolio Project

---

## 1. PROJECT OVERVIEW

### 1.1 Origin
Academic project from ENSGTI (École Nationale Supérieure en Génie des Technologies Industrielles), Pau, France — May 2018. Original authors: Clara Leroux & Younes Ajeddig. Supervised by Prof. Jean-Michel Reneaume.

### 1.2 Objective
Refactor a legacy Fortran 90 simulation code into a modern web application for portfolio demonstration. The scientific core (Fortran + DISCO solver) remains unchanged; we add a Python/Streamlit frontend for interactive visualization.

### 1.3 Scientific Domain
- **Process**: Batch distillation (Rayleigh distillation)
- **System**: Single-stage flash unit (reboiler) at fixed pressure and heat duty
- **Application**: Ternary mixture Chloroform-Methanol-Acetone separation
- **Mathematics**: Differential-Algebraic Equations (DAE) system, index-1

---

## 2. PHYSICS & MATHEMATICAL MODEL

### 2.1 System Description

```
        V(t), y(t)
           ↑
    ┌──────┴──────┐
    │             │
    │   VAPOR     │
    │   ~~~~~~~~  │
    │   LIQUID    │
    │  U(t), x(t) │
    │    T(t)     │
    └──────┬──────┘
           │
          Q (heat input)
```

| Symbol | Description | Unit |
|--------|-------------|------|
| t | Time | s |
| U | Liquid holdup (molar) | kmol |
| x_i | Liquid mole fraction of component i | - |
| y_i | Vapor mole fraction of component i | - |
| T | Temperature | K |
| V | Vapor flowrate | kmol/s |
| h^L | Liquid molar enthalpy | J/kmol |
| P | Pressure (fixed) | Pa |
| Q | Heat duty (fixed) | W |
| nc | Number of components | - |

### 2.2 Model Equations

**Phase 1 — Monophasic heating** (T < T_bubble)

| Equation | Expression |
|----------|------------|
| Energy balance | U · dh^L/dt = Q |
| Constitutive | h^L(t) - mh^L(T(t), P, x) = 0 |
| Constraints | dx_i/dt = 0, dU/dt = 0 |

**Phase 2 — Diphasic distillation** (T ≥ T_bubble)

| Equation | Expression |
|----------|------------|
| Total mass balance | dU/dt + V = 0 |
| Component mass balance | U·dx_i/dt + x_i·dU/dt + V·y_i = 0 |
| Energy balance | U·dh/dt + h·dU/dt + V·h^V(T,P,y) - Q = 0 |
| VLE equilibrium | y_i - K_i(T,P,x,y)·x_i = 0 |
| Summation | Σ(x_i - y_i) = 0 |

**State vector dimension**: 2·nc + 4 variables

### 2.3 Thermodynamic Models

**Equilibrium constant (γ-φ approach, ideal gas assumption):**
```
K_i(T,P,x) = γ_i(T,x) · P_i^sat(T) / P
```

**Activity coefficients**: NRTL model
```
ln(γ_i) = [Σ_j(τ_ji·G_ji·x_j)] / [Σ_k(G_ki·x_k)] 
        + Σ_j{ x_j·G_ij / Σ_k(G_kj·x_k) · [τ_ij - Σ_m(x_m·τ_mj·G_mj)/Σ_k(G_kj·x_k)] }

where:
  τ_ij = (g_ij - g_jj) / (R·T)
  G_ij = exp(-α_ij · τ_ij)
  α_ij = α_ji (symmetry)
```

**Vapor pressure**: Extended Antoine equation
```
P_sat(T) = exp(A + B/T + C·ln(T) + D·T^E)
```

**Enthalpies** (reference: pure liquid at T_ref = 298.15 K, h = 0):
```
h_i^L = Cp_i^liq · (T - T_ref) - R·T² · ∂ln(γ_i)/∂T
h_i^V = Cp_i^liq · (T_eb,i - T_ref) + ΔH_vap,i + Cp_i^vap · (T - T_eb,i)
```

### 2.4 Component Data (Chloroform / Methanol / Acetone)

| Property | Chloroform | Methanol | Acetone | Unit |
|----------|------------|----------|---------|------|
| T_eb (1 atm) | 334.33 | 337.85 | 329.44 | K |
| ΔH_vap | 2.95E+07 | 3.53E+07 | 2.96E+07 | J/kmol |
| Cp^vap | 6.89E+04 | 4.64E+04 | 8.05E+04 | J/kmol/K |
| Cp^liq | 1.17E+05 | 8.91E+04 | 1.34E+05 | J/kmol/K |
| Antoine A | 146.43 | 81.768 | 69.006 | - |
| Antoine B | -7792.3 | -6876 | -5599.6 | - |
| Antoine C | -20.614 | -8.7078 | -7.0985 | - |
| Antoine D | 0.024578 | 7.1926E-06 | 6.2237E-06 | - |
| Antoine E | 1 | 2 | 2 | - |

NRTL binary interaction parameters: extract from ProSim Plus database or DECHEMA.

---

## 3. NUMERICAL METHODS

### 3.1 DAE Solver: DISCO

**D.I.S.Co** = "Do Integrate by a Software COmponent"

- **Method**: Gear's BDF (Backward Differentiation Formula)
- **Type**: Implicit, variable order (1-5), variable step
- **Approach**: Predictor-corrector with Newton-Raphson iteration
- **Jacobians**: Computed numerically (finite differences) — MITER = 2

**Key subroutines provided by user:**
| Subroutine | Purpose |
|------------|---------|
| FX | Compute residual vector F = G(t,X) - A(t,X)·dX/dt |
| DFDX | Jacobian ∂F/∂X (optional if numerical) |
| DFDXDOT | Mass matrix ∂F/∂(dX/dt) (optional if numerical) |
| GEX | Event functions G(X) = 0 for phase transition detection |

**DISCO call signature:**
```fortran
CALL DISCO(FX, DFDX, DFDXDOT,
           N, X, XDOT, T, TOUT,
           ITOL, RTOL, ATOL,
           ITASK, ISTATE, IOPT,
           RWORK, LRW, IWORK, LIW, MF,
           GEX, LG, JROOT, BOOL,
           RPAR, LRP, IPAR, LIP)
```

### 3.2 Event Handling

Phase transition (monophasic → diphasic) detected via GEX:
```fortran
G(1) = T - T_bubble(x, P)
```
When ISTATE = 3 returned, event occurred → reinitialize for phase 2.

### 3.3 Bubble Point Calculation

Newton-Raphson iteration:
```
f(T) = Σ K_i(T,P,x)·x_i - 1 = 0
T_new = T_old - f(T_old) / f'(T_old)
```
Derivative computed by finite difference.

---

## 4. TARGET ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────┐
│                         STREAMLIT APP                           │
│  ┌──────────────┐  ┌────────────────┐  ┌─────────────────────┐  │
│  │  Input Panel │  │ Ternary Diagram│  │  Time Series Plots  │  │
│  │  - P, Q      │  │  (interactive) │  │  - T(t), U(t)       │  │
│  │  - x0 picker │  │  - trajectory  │  │  - x(t), y(t)       │  │
│  │  - T0        │  │  - azeotropes  │  │  - V(t)             │  │
│  └──────────────┘  └────────────────┘  └─────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │ subprocess.run()
                            ▼
┌───────────────────────────────────────────────────────────────────┐
│                      PYTHON WRAPPER                               │
│  - Write input.dat from user parameters                           │
│  - Execute Fortran binary                                         │
│  - Parse output.csv → pandas.DataFrame                            │
│  - Error handling (ISTATE codes)                                  │
└───────────────────────────┬───────────────────────────────────────┘
                            │ stdin/stdout or file I/O
                            ▼
┌───────────────────────────────────────────────────────────────────┐
│                      FORTRAN CORE                                 │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │  main   │→ │ init    │→ │  DISCO  │→ │ thermo  │  │ output  │ │
│  │         │  │ T_bubble│  │ (solve) │  │ NRTL/K  │  │ writer  │ │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘  └─────────┘ │
└───────────────────────────────────────────────────────────────────┘
```

---

## 5. FUNCTIONAL SPECIFICATIONS

### 5.1 Input Parameters (User-facing)

| Parameter | Type | Range | Default | Unit |
|-----------|------|-------|---------|------|
| Pressure | float | 0.2 - 10 | 1.0 | atm |
| Heat duty | float | 1E3 - 1E6 | 4E4 | W |
| Initial charge | float | 0.1 - 10 | 1.0 | kmol |
| Initial temperature | float | 280 - 400 | auto (T_bubble) | K |
| Initial composition | float[3] | Σ = 1 | [0.2, 0.3, 0.5] | - |
| Simulation time | float | 100 - 10000 | 1000 | s |
| Output interval | float | 0.1 - 10 | 1.0 | s |
| Thermodynamic model | enum | NRTL / Ideal | NRTL | - |

### 5.2 Output Data

| Column | Description | Unit |
|--------|-------------|------|
| t | Time | s |
| U | Liquid holdup | kmol |
| T | Temperature | K |
| x_1, x_2, x_3 | Liquid mole fractions | - |
| y_1, y_2, y_3 | Vapor mole fractions | - |
| V | Vapor flowrate | kmol/s |
| h_L | Liquid enthalpy | J/kmol |
| phase | 1 = monophasic, 2 = diphasic | - |

### 5.3 Visualization Requirements

1. **Ternary diagram**
   - Clickable to set initial composition
   - Display trajectory x(t) and y(t) with time color gradient
   - Mark azeotrope locations (data from literature)
   - Show distillation boundary ("selle")

2. **Time series** (4 subplots)
   - T(t) with T_bubble horizontal line
   - U(t) 
   - x_i(t) — 3 curves
   - y_i(t) — 3 curves

3. **Parameter study** (optional tab)
   - t_total vs Q curve
   - t_total vs P curve
   - Overlay trajectories for different x0

4. **Animation** (bonus)
   - Animated marker on ternary diagram
   - Export as GIF

### 5.4 Error Handling

| ISTATE | Meaning | User message |
|--------|---------|--------------|
| 2 | Success | - |
| 3 | Event detected | Phase transition (internal) |
| -1 | Max steps exceeded | "Increase simulation time or reduce tolerance" |
| -4 | Singular Jacobian | "Numerical instability — check initial conditions" |
| -5 | Convergence failure | "Convergence failed — try different initial composition" |
| -8 | Initial dX/dt failed | "Cannot compute initial derivatives — check inputs" |

---

## 6. NON-FUNCTIONAL REQUIREMENTS

### 6.1 Performance
- Simulation < 5s for 1000s simulated time on standard hardware
- UI responsive during computation (use threading or subprocess)

### 6.2 Portability
- Fortran compiled with gfortran (GCC)
- Python 3.10+
- Cross-platform: Linux, macOS, Windows (via WSL or native gfortran)

### 6.3 Code Quality
- Fortran: Modern free-form (.f90), explicit interfaces, no GOTO
- Python: Type hints, docstrings, PEP8
- README with build instructions
- Dockerfile for reproducible environment

---

## 7. FILE FORMATS

### 7.1 Input file (input.dat)
```
# Rayleigh Distillation Input
NC          3
P_PA        101325.0
Q_W         40000.0
U0_KMOL     1.0
T0_K        -1.0          # -1 = auto (bubble point)
X0          0.2  0.3  0.5
T_FINAL_S   1000.0
DT_OUT_S    1.0
MODEL       NRTL          # NRTL or IDEAL
```

### 7.2 Output file (output.csv)
```csv
t,U,T,x1,x2,x3,y1,y2,y3,V,hL,phase
0.000,1.0000,300.000,0.2000,0.3000,0.5000,0.0000,0.0000,0.0000,0.0000,0.0000,1
1.000,1.0000,308.234,0.2000,0.3000,0.5000,0.0000,0.0000,0.0000,0.0000,1234.5,1
...
```

### 7.3 Azeotrope data (azeotropes.json)
```json
{
  "binary": [
    {"components": [1, 3], "x": [0.65, 0.35], "T_K": 338.19},
    {"components": [2, 3], "x": [0.21, 0.79], "T_K": 328.65},
    {"components": [1, 2], "x": [0.66, 0.34], "T_K": 326.85}
  ],
  "ternary": [
    {"x": [0.21, 0.43, 0.36], "T_K": 330.29}
  ]
}
```

---

## 8. DEVELOPMENT PRIORITIES

| Priority | Task | Effort |
|----------|------|--------|
| **P0** | Compile & run original Fortran code | 1h |
| **P0** | Standardize I/O format (input.dat / output.csv) | 2h |
| **P1** | Python wrapper with subprocess | 2h |
| **P1** | Basic Streamlit UI (inputs + time plots) | 3h |
| **P2** | Interactive ternary diagram | 4h |
| **P2** | Azeotrope markers + boundary curve | 2h |
| **P3** | Parameter study tab | 3h |
| **P3** | Animation export | 2h |
| **P4** | Dockerfile + CI | 2h |
| **P4** | Documentation + README | 2h |

---

## 9. REFERENCES

1. ENSGTI course materials — "Modélisation des Opérations Unitaires" (J.M. Reneaume)
2. D.I.S.Co user manual (attached: DISCo.pdf)
3. Original project report (attached: rapport_distillation_batch.pdf)
4. NRTL model: Renon & Prausnitz, AIChE J. 14(1), 135-144, 1968
5. Experiment subjects (attached: projet_distillation_batch.pdf)

---

## 10. GLOSSARY

| Term | Definition |
|------|------------|
| DAE | Differential-Algebraic Equation |
| BDF | Backward Differentiation Formula |
| VLE | Vapor-Liquid Equilibrium |
| NRTL | Non-Random Two-Liquid (activity coefficient model) |
| Azeotrope | Mixture where x = y (no separation by distillation) |
| Residue curve | Trajectory of liquid composition during batch distillation |
| Distillation boundary | Curve separating regions converging to different nodes |

---

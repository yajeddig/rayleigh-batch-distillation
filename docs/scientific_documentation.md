# SCIENTIFIC DOCUMENTATION
## Dynamic Simulation of Rayleigh Batch Distillation

---

## Table of Contents

1. [System Definition](#1-system-definition)
2. [Modeling Assumptions](#2-modeling-assumptions)
3. [Physical Phenomena Modeled](#3-physical-phenomena-modeled)
4. [Model Equations (MESH)](#4-model-equations-mesh)
5. [Thermodynamic Closure](#5-thermodynamic-closure)
6. [Numerical Resolution Method](#6-numerical-resolution-method)
7. [Algorithmic Architecture](#7-algorithmic-architecture)

---

## 1. System Definition

### 1.1 Physical Description

The system under study is a single-stage separation unit operating in batch mode, commonly referred to as **Rayleigh distillation** or **simple distillation**.

```
                    Exiting vapor
                     V(t), y_i(t)
                         ↑
                    ═════╧═════
                   ║           ║
                   ║  ~~~~~~~~ ║ ← Liquid-vapor interface
                   ║           ║
                   ║  LIQUID   ║
                   ║  U(t)     ║ ← Molar holdup
                   ║  x_i(t)   ║ ← Composition
                   ║  T(t)     ║ ← Temperature
                   ║           ║
                   ╚═════╤═════╝
                         │
                        ─┴─
                        \Q/  ← Heat input (constant)
                         V
```

**Figure 1** — Batch reboiler schematic

### 1.2 System Variables

| Variable | Symbol | Unit | Nature |
|----------|--------|------|--------|
| Time | t | s | Independent |
| Liquid molar holdup | U | kmol | State (differential) |
| Liquid mole fraction of component i | x_i | - | State (differential) |
| Vapor mole fraction of component i | y_i | - | State (algebraic) |
| Temperature | T | K | State (algebraic) |
| Liquid molar enthalpy | h^L | J/kmol | State (differential) |
| Vapor molar flowrate | V | kmol/s | State (algebraic) |
| Pressure | P | Pa | Parameter (fixed) |
| Heat duty | Q | W | Parameter (fixed) |

### 1.3 Chemical System Under Study

Ternary mixture: **Chloroform (1) — Methanol (2) — Acetone (3)**

This system exhibits:
- 3 binary azeotropes
- 1 ternary azeotrope
- Distillation boundaries (saddles) delimiting convergence regions

| Azeotrope | x_CHCl3 | x_MeOH | x_Acetone | T (K) | Type |
|-----------|---------|--------|-----------|-------|------|
| Binary 1-3 | 0.65 | 0 | 0.35 | 338.19 | Maximum |
| Binary 2-3 | 0 | 0.21 | 0.79 | 328.65 | Minimum |
| Binary 1-2 | 0.66 | 0.34 | 0 | 326.85 | Minimum |
| Ternary | 0.21 | 0.43 | 0.36 | 330.29 | Saddle |

---

## 2. Modeling Assumptions

### 2.1 System Assumptions

| # | Assumption | Justification |
|---|------------|---------------|
| H1 | Perfectly mixed system | Spatial uniformity of intensive properties |
| H2 | Instantaneous vapor-liquid thermodynamic equilibrium | Fast transfer kinetics vs. process dynamics |
| H3 | No vapor accumulation in headspace | Negligible vapor volume, quasi-steady regime |
| H4 | Constant and uniform pressure | Negligible pressure drops |
| H5 | Constant heat duty Q | Imposed operating condition |
| H6 | Adiabatic system except for Q input | Heat losses neglected |

### 2.2 Thermodynamic Assumptions

| # | Assumption | Consequence |
|---|------------|-------------|
| H7 | Vapor phase = ideal gas | φ_i^V = 1 (fugacity coefficient) |
| H8 | Poynting factor = 1 | Valid if P - P_sat < 10 bar |
| H9 | Constant Cp^L and Cp^V | Independent of T (simplification) |
| H10 | Constant ΔH_vap | Taken at pure component T_eb (simplification) |
| H11 | Mixing volumes neglected | No pressure effect on h^L |

### 2.3 Validity Domain

```
Model validity domain:
├── Pressure: 0.2 atm < P < 10 atm
├── Temperature: T < 150°C (NRTL validity)
├── Composition: entire ternary domain
└── Regime: batch only (no reflux)
```

---

## 3. Physical Phenomena Modeled

### 3.1 Phenomena Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    MODELED PHENOMENA                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │     HEAT     │    │    PHASE     │    │     MASS     │      │
│  │   TRANSFER   │───→│  EQUILIBRIUM │───→│   TRANSFER   │      │
│  │              │    │              │    │              │      │
│  │  Q → ΔT → h  │    │   L ⇌ V      │    │  U↓, V↑     │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                   │                   │               │
│         ▼                   ▼                   ▼               │
│  ┌──────────────────────────────────────────────────────┐      │
│  │              TEMPORAL EVOLUTION                       │      │
│  │         T(t), x_i(t), y_i(t), U(t), V(t)             │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 Phenomena Description

**Phase 1 — Monophasic Heating** (T < T_bubble)

The liquid is heated without phase change. The energy input only increases temperature:

- No mass transfer (V = 0)
- Constant composition (dx_i/dt = 0)
- Constant holdup (dU/dt = 0)
- Increasing temperature (dT/dt > 0)

**Phase 2 — Diphasic Distillation** (T ≥ T_bubble)

Vaporization begins. The coupled phenomena are:

| Phenomenon | Description | Associated Equation |
|------------|-------------|---------------------|
| Vaporization | L→V molecular transfer | Total mass balance |
| Differential enrichment | Volatiles preferentially vaporized | Partial balances + equilibrium |
| Enthalpy consumption | Latent heat of vaporization | Energy balance |
| T_bubble evolution | T_bubble = f(x) changes with x | Equilibrium |

### 3.3 Coupling Between Phenomena

```
                    ┌─────────┐
           ┌───────│    Q    │───────┐
           │       └─────────┘       │
           ▼                         ▼
      ┌─────────┐               ┌─────────┐
      │  dh/dt  │──────────────→│    V    │
      └─────────┘               └────┬────┘
           │                         │
           │    ┌─────────┐          │
           └───→│    T    │←─────────┘
                └────┬────┘
                     │
        ┌────────────┼────────────┐
        ▼            ▼            ▼
   ┌─────────┐  ┌─────────┐  ┌─────────┐
   │   K_i   │  │   h^V   │  │   h^L   │
   └────┬────┘  └─────────┘  └─────────┘
        │
        ▼
   ┌─────────┐
   │   y_i   │──────→ Partial balances ──→ dx_i/dt
   └─────────┘
```

**Figure 2** — Variable dependency graph

---

## 4. Model Equations (MESH)

The MESH formalism (Mass, Equilibrium, Summation, entHalpy) structures distillation equations.

### 4.1 General DAE System Form

The model is written as a differential-algebraic equation (DAE) system:

```
A(t, X) · dX/dt = G(t, X)
```

Where:
- X = state vector of dimension N = 2·nc + 4
- A = mass matrix (singular for algebraic equations)
- G = right-hand side

### 4.2 Phase 1 — Monophasic System

**Reduced state vector:**
```
X = [T, h^L]ᵀ
```

**Equations:**

| # | Type | Equation | Residual F |
|---|------|----------|------------|
| E1 | Algebraic | Constitutive relation | h^L - mh^L(T, P, x) = 0 |
| E2 | Differential | Energy balance | U · dh^L/dt - Q = 0 |

**Matrix form:**
```
┌     ┐   ┌      ┐     ┌              ┐
│ 0 0 │   │ dT/dt│     │ h^L - mh^L(T)│
│     │ · │      │  =  │              │
│ 0 U │   │dh/dt │     │      Q       │
└     ┘   └      ┘     └              ┘
```

### 4.3 Phase 2 — Complete Diphasic System

**Complete state vector:**
```
X = [U, x_1, ..., x_nc, y_1, ..., y_nc, T, h^L, V]ᵀ

Dimension: N = 2·nc + 4 = 10 (for nc = 3)
```

**Equation ordering:**

| # | Type | Category | Equation |
|---|------|----------|----------|
| M1 | Diff | Mass (total) | dU/dt + V = 0 |
| M2..M(nc+1) | Diff | Mass (partial) | U·dx_i/dt + x_i·dU/dt + V·y_i = 0 |
| E1..E(nc) | Alg | Equilibrium | y_i - K_i(T,P,x,y)·x_i = 0 |
| S1 | Alg | Summation | Σx_i - Σy_i = 0 |
| H1 | Alg | Enthalpy (const.) | h^L - mh^L(T, P, x) = 0 |
| H2 | Diff | Enthalpy (balance) | U·dh/dt + h·dU/dt + V·h^V - Q = 0 |

### 4.4 Equation Development

#### M — Mass Balances

**Total balance (M1):**
```
dU/dt = -V                                                    (1)
```

**Partial balance on component i (M2 to M4):**

Accumulation = Input - Output
```
d(U·x_i)/dt = 0 - V·y_i

U·dx_i/dt + x_i·dU/dt = -V·y_i                               (2)
```

Substituting (1) into (2):
```
U·dx_i/dt = V·(x_i - y_i)                                    (3)
```

> **Interpretation**: If y_i > x_i (more volatile compound), then dx_i/dt < 0: the liquid becomes depleted in the volatile compound.

#### E — Thermodynamic Equilibria

**Vapor-liquid equilibrium (E1 to E3):**
```
y_i = K_i(T, P, x, y) · x_i                                  (4)
```

With K_i defined by the γ-φ approach (cf. section 5).

#### S — Summation

**Normalization constraint (S1):**
```
Σ(i=1 to nc) x_i = 1
Σ(i=1 to nc) y_i = 1
```

Form used (single independent equation):
```
Σ(i=1 to nc) (x_i - y_i) = 0                                 (5)
```

#### H — Enthalpy Balances

**Constitutive relation (H1):**
```
h^L(t) = mh^L(T(t), P, x(t))                                 (6)
```

**Energy balance on the open system (H2):**

General form:
```
d(U·h^L)/dt = Q - V·h^V
```

Expanded:
```
U·dh^L/dt + h^L·dU/dt = Q - V·h^V                            (7)
```

Substituting dU/dt = -V:
```
U·dh^L/dt = Q - V·(h^V - h^L)
U·dh^L/dt = Q - V·Δh_vap^mixture                             (8)
```

> **Interpretation**: The energy input Q serves to (i) vaporize the liquid (term V·Δh_vap) and (ii) modify the temperature of the remaining liquid (term U·dh^L/dt).

### 4.5 Complete Matrix Structure

For nc = 3, the system is written:

```
       ┌                                         ┐
       │ 1   0   0   0   0   0   0   0   0   0   │
       │x_1  U   0   0   0   0   0   0   0   0   │
       │x_2  0   U   0   0   0   0   0   0   0   │
       │x_3  0   0   U   0   0   0   0   0   0   │
   A = │ 0   0   0   0   0   0   0   0   0   0   │  ← Algebraic
       │ 0   0   0   0   0   0   0   0   0   0   │
       │ 0   0   0   0   0   0   0   0   0   0   │
       │ 0   0   0   0   0   0   0   0   0   0   │
       │ 0   0   0   0   0   0   0   0   0   0   │
       │h^L  0   0   0   0   0   0   0   U   0   │
       └                                         ┘
```

### 4.6 Initial Conditions

**Phase 1:**
```
t = 0:
  T(0) = T_0 (given, typically 300 K)
  h^L(0) = mh^L(T_0, P, x_0)
  U(0) = U_0 (given)
  x_i(0) = x_i,0 (given)
```

**Phase 1 → Phase 2 Transition:**
```
At t = t_bubble (detected by event T = T_bubble):
  Reinitialization with:
    V(0⁺) calculated from energy balance: V = Q / Δh_vap
    y_i(0⁺) = K_i · x_i (instantaneous flash)
```

---

## 5. Thermodynamic Closure

### 5.1 Equilibrium Constant K_i

**γ-φ approach with ideal gas assumption:**

```
        γ_i(T, x) · P_i^sat(T)
K_i = ─────────────────────────                              (9)
                 P
```

Where:
- γ_i = activity coefficient (liquid phase)
- P_i^sat = pure component vapor pressure
- P = total system pressure

### 5.2 Vapor Pressure

**Extended Antoine equation:**

```
P_i^sat(T) = exp(A_i + B_i/T + C_i·ln(T) + D_i·T^(E_i))     (10)
```

| Parameter | Chloroform | Methanol | Acetone |
|-----------|------------|----------|---------|
| A | 146.43 | 81.768 | 69.006 |
| B | -7792.3 | -6876 | -5599.6 |
| C | -20.614 | -8.7078 | -7.0985 |
| D | 0.024578 | 7.1926×10⁻⁶ | 6.2237×10⁻⁶ |
| E | 1 | 2 | 2 |

*T in Kelvin, P^sat in Pascal*

### 5.3 NRTL Model for γ_i

**Activity coefficient expression:**

```
            Σ_j (τ_ji · G_ji · x_j)       Σ_j [x_j · G_ij · (τ_ij - Σ_m(x_m·τ_mj·G_mj)/Σ_k(G_kj·x_k))]
ln(γ_i) = ────────────────────────── + ──────────────────────────────────────────────────────────────
               Σ_k (G_ki · x_k)                              Σ_k (G_kj · x_k)
                                                                                                    (11)
```

**Model parameters:**

```
τ_ij = (g_ij - g_jj) / (R·T)           (interaction parameter)
G_ij = exp(-α_ij · τ_ij)               (Boltzmann factor)
α_ij = α_ji                            (non-randomness parameter)
```

**Binary Interaction Parameter (BIP) matrix:**

Parameters (g_ij - g_jj) are sourced from DECHEMA or ProSim Plus databases.

```
         ┌                              ┐
         │    0      Δg_12    Δg_13    │
Δg_ij =  │  Δg_21     0      Δg_23    │   [J/mol]
         │  Δg_31   Δg_32      0      │
         └                              ┘
```

### 5.4 Enthalpy Model

**Chosen reference:**
```
Reference state: Pure liquid at T_ref = 298.15 K, P_ref = 1 atm
h_i^L,ref = 0 for all i
```

**Mixture liquid molar enthalpy:**

```
h^L(T, x) = Σ_i x_i · [Cp_i^L · (T - T_ref) - R·T² · ∂ln(γ_i)/∂T]     (12)
            \_____________________/   \__________________________/
               Pure component term         Excess enthalpy
```

The excess term derives from the Gibbs-Helmholtz relation:
```
h^E = -R·T² · Σ_i x_i · ∂ln(γ_i)/∂T
```

**Mixture vapor molar enthalpy:**

```
h^V(T, y) = Σ_i y_i · [Cp_i^L·(T_eb,i - T_ref) + ΔH_vap,i + Cp_i^V·(T - T_eb,i)]   (13)
```

Implicit thermodynamic path:
```
Liq(T_ref) ──Cp^L──→ Liq(T_eb) ──ΔH_vap──→ Vap(T_eb) ──Cp^V──→ Vap(T)
```

**Pure component thermal properties:**

| Property | Chloroform | Methanol | Acetone | Unit |
|----------|------------|----------|---------|------|
| T_eb | 334.33 | 337.85 | 329.44 | K |
| ΔH_vap | 2.95×10⁷ | 3.53×10⁷ | 2.96×10⁷ | J/kmol |
| Cp^V | 6.89×10⁴ | 4.64×10⁴ | 8.05×10⁴ | J/kmol/K |
| Cp^L | 1.17×10⁵ | 8.91×10⁴ | 1.34×10⁵ | J/kmol/K |

---

## 6. Numerical Resolution Method

### 6.1 Mathematical Nature of the Problem

The system is an **index-1 DAE (Differential-Algebraic Equation)**:

```
A(t,X) · dX/dt = G(t,X)
```

- **Index 1**: A single differentiation transforms the DAE into an ODE
- **Singular mass matrix**: det(A) = 0 (algebraic equations)

### 6.2 DISCO Solver — Gear Method (BDF)

**Principle:** Implicit multi-step methods with variable order and step size.

**BDF formula of order q:**
```
Σ(j=0 to q) α_j · X_{n-j} = h · β · dX/dt|_{n}
```

For order 2 (BDF2):
```
(3/2)·X_n - 2·X_{n-1} + (1/2)·X_{n-2} = h · dX/dt|_n
```

**Predictor-corrector scheme:**

```
┌─────────────────────────────────────────────────────────────┐
│  PREDICTOR (explicit)                                       │
│  X_n^(0) = polynomial extrapolation from X_{n-1}, ...       │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────┐
│  CORRECTOR (implicit, iterated)                             │
│  For k = 0, 1, 2, ... until convergence:                    │
│                                                             │
│    Residual: R^(k) = A·(X_n^(k) - ψ)/h - G(t_n, X_n^(k))   │
│                                                             │
│    Newton: J·ΔX = -R^(k)                                    │
│            X_n^(k+1) = X_n^(k) + ΔX                         │
│                                                             │
│    with J = (1/h·β)·A - ∂G/∂X  (system Jacobian)           │
└─────────────────────────────────────────────────────────────┘
```

### 6.3 Jacobian Computation

**Numerical Jacobian by finite differences:**

```
∂F_i/∂X_j ≈ [F_i(X + ε·e_j) - F_i(X)] / ε
```

With ε = √(machine_epsilon) · max(|X_j|, 1)

**Dynamic operator M:**
```
M = δx·β · ∂G/∂X - ∂A/∂X · (X - ψ) - A
```

Where:
- δx = time step
- β = BDF coefficient
- ψ = linear combination of previous steps

### 6.4 Step and Order Control

**Local error estimation:**
```
E_local = ||X_n - X_n^pred|| / (RTOL·||X_n|| + ATOL)
```

**Acceptance criterion:**
```
If E_local ≤ 1: step accepted, possible increase of h or q
If E_local > 1: step rejected, reduction of h or q
```

**Recommended tolerances:**
```
RTOL = 1×10⁻⁶ (relative error)
ATOL = 1×10⁻⁸ (absolute error)
```

### 6.5 Event Handling (Discontinuities)

**Detection:** Event function g(t, X) monitored at each step.

```fortran
SUBROUTINE GEX(N, T, X, XDOT, G, LG, ...)
  G(1) = T - T_bubble(x, P)    ! Phase 1 → Phase 2
  G(2) = U - U_min             ! End of distillation
END SUBROUTINE
```

**Localization:** When g changes sign, bisection search for t*.

**Treatment:** At t = t*, ISTATE = 3 returned. System reinitialization for the new phase.

---

## 7. Algorithmic Architecture

### 7.1 Main Algorithm

```
┌─────────────────────────────────────────────────────────────────┐
│                      MAIN ALGORITHM                             │
└─────────────────────────────────────────────────────────────────┘

BEGIN
│
├──► READ DATA
│    ├── nc, P, Q, U_0, T_0, x_0[], t_final, dt_out
│    └── NRTL parameters, Antoine, pure component properties
│
├──► PHASE 1 INITIALIZATION
│    ├── Calculate T_bubble(x_0, P) via Newton-Raphson
│    ├── If T_0 < 0: T_0 ← T_bubble (start at boiling)
│    ├── h_0 ← mh_L(T_0, P, x_0)
│    ├── Initialize state vector X = [T_0, h_0]
│    └── ISTATE ← 1, PHASE_FLAG ← 1 (monophasic)
│
├──► TIME LOOP
│    │
│    │   WHILE t < t_final AND U > U_min:
│    │   │
│    │   ├──► CALL DISCO(FX, DFDX, DFDXDOT, ..., GEX, ...)
│    │   │
│    │   ├──► IF ISTATE = 3 (event detected):
│    │   │    │
│    │   │    ├── IF PHASE_FLAG = 1: (mono → diphasic transition)
│    │   │    │    ├── Calculate y_i = K_i · x_i
│    │   │    │    ├── Calculate initial V from energy balance
│    │   │    │    ├── Extend state vector X
│    │   │    │    ├── PHASE_FLAG ← 2
│    │   │    │    └── ISTATE ← 1 (reinitialization)
│    │   │    │
│    │   │    └── IF PHASE_FLAG = 2: (end of distillation)
│    │   │         └── EXIT LOOP
│    │   │
│    │   ├──► IF ISTATE = 2 (step successful):
│    │   │    └── Write results if t ≥ t_next_out
│    │   │
│    │   └──► IF ISTATE < 0 (error):
│    │        └── Display error, EXIT LOOP
│    │
│    END WHILE
│
├──► WRITE FINAL RESULTS
│
└──► END
```

### 7.2 FX Subroutine (Residual Calculation)

```
┌─────────────────────────────────────────────────────────────────┐
│                    FX SUBROUTINE                                │
│         Compute residual vector F = G(t,X) - A·dX/dt           │
└─────────────────────────────────────────────────────────────────┘

INPUT: N, t, X[], XDOT[], RPAR[], IPAR[]
OUTPUT: F[]

BEGIN
│
├──► EXTRACT variables from X[]
│    (U, x_i, y_i, T, h_L, V depending on phase)
│
├──► COMPUTE THERMODYNAMIC PROPERTIES
│    ├── P_sat_i(T) for i = 1..nc
│    ├── γ_i(T, x) via NRTL for i = 1..nc
│    ├── K_i = γ_i · P_sat_i / P
│    ├── h_L_calc = mh_L(T, P, x)
│    └── h_V_calc = mh_V(T, P, y)
│
├──► IF PHASE = 1 (monophasic):
│    │   F(1) = h_L - h_L_calc
│    │   F(2) = U · XDOT(h_L) - Q
│    │
├──► ELSE (diphasic):
│    │   F(1) = XDOT(U) + V                          # Total balance
│    │   FOR i = 1..nc:
│    │       F(1+i) = U·XDOT(x_i) + x_i·XDOT(U) + V·y_i  # Partial balances
│    │   END FOR
│    │   FOR i = 1..nc:
│    │       F(1+nc+i) = y_i - K_i · x_i             # Equilibria
│    │   END FOR
│    │   F(2·nc+2) = Σ(x_i) - Σ(y_i)                 # Summation
│    │   F(2·nc+3) = h_L - h_L_calc                  # Constitutive
│    │   F(2·nc+4) = U·XDOT(h_L) + h_L·XDOT(U) + V·h_V - Q  # Energy
│
└──► END
```

### 7.3 Bubble Point Temperature Calculation

```
┌─────────────────────────────────────────────────────────────────┐
│              BUBBLE POINT TEMPERATURE CALCULATION               │
│                      Newton-Raphson                             │
└─────────────────────────────────────────────────────────────────┘

INPUT: x[], P
OUTPUT: T_bubble

BEGIN
│
├──► T ← initial estimate (weighted average of T_eb,i)
│
├──► FOR iter = 1..max_iter:
│    │
│    ├── Calculate K_i(T, P, x) for i = 1..nc
│    │
│    ├── f(T) = Σ(K_i · x_i) - 1
│    │
│    ├── IF |f(T)| < tolerance:
│    │    └── RETURN T
│    │
│    ├── f'(T) ≈ [f(T + δT) - f(T)] / δT    (finite difference)
│    │
│    └── T ← T - f(T) / f'(T)
│
├──► IF not converged:
│    └── ERROR "T_bubble calculation did not converge"
│
└──► END
```

### 7.4 DISCO Data Flow

```
                        ┌─────────────┐
                        │   DISCO     │
                        │  (solver)   │
                        └──────┬──────┘
                               │
           ┌───────────────────┼───────────────────┐
           │                   │                   │
           ▼                   ▼                   ▼
    ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
    │     FX      │     │    DFDX     │     │  DFDXDOT    │
    │ (residuals) │     │ (Jacobian)  │     │   (mass)    │
    └──────┬──────┘     └──────┬──────┘     └──────┬──────┘
           │                   │                   │
           │            ┌──────┴──────┐            │
           │            │  Numerical  │            │
           │            │ perturbation│            │
           │            └──────┬──────┘            │
           │                   │                   │
           └───────────────────┼───────────────────┘
                               │
                               ▼
                        ┌─────────────┐
                        │   THERMO    │
                        ├─────────────┤
                        │ • NRTL (γ)  │
                        │ • Psat      │
                        │ • K_i       │
                        │ • h^L, h^V  │
                        └─────────────┘
```

### 7.5 Call Count Per Time Step

For a system of dimension N with numerical Jacobian:

| Subroutine | Calls per step |
|------------|----------------|
| GEX | 2 (before and after) |
| FX | 2N + 2 (perturbations + evaluations) |
| Thermo calculations | 2N + 2 (via FX) |

For nc = 3 (N = 10): **24 FX evaluations per accepted step**.

---

## Appendices

### A. Complete Nomenclature

| Symbol | Description | SI Unit |
|--------|-------------|---------|
| A | Mass matrix | - |
| Cp^L | Liquid heat capacity | J/(kmol·K) |
| Cp^V | Vapor heat capacity | J/(kmol·K) |
| G_ij | NRTL Boltzmann factor | - |
| g_ij | Binary interaction energy | J/mol |
| h^E | Excess enthalpy | J/kmol |
| h^L | Liquid molar enthalpy | J/kmol |
| h^V | Vapor molar enthalpy | J/kmol |
| ΔH_vap | Enthalpy of vaporization | J/kmol |
| K_i | Equilibrium constant | - |
| nc | Number of components | - |
| P | Pressure | Pa |
| P^sat | Vapor pressure | Pa |
| Q | Heat duty | W |
| R | Ideal gas constant | 8314 J/(kmol·K) |
| T | Temperature | K |
| T_bubble | Bubble point temperature | K |
| t | Time | s |
| U | Liquid molar holdup | kmol |
| V | Vapor molar flowrate | kmol/s |
| x_i | Liquid mole fraction | - |
| y_i | Vapor mole fraction | - |
| α_ij | NRTL non-randomness parameter | - |
| γ_i | Activity coefficient | - |
| τ_ij | NRTL interaction parameter | - |

### B. Bibliographic References

1. Renon, H., & Prausnitz, J. M. (1968). Local compositions in thermodynamic excess functions for liquid mixtures. *AIChE Journal*, 14(1), 135-144.

2. Gear, C. W. (1971). *Numerical Initial Value Problems in Ordinary Differential Equations*. Prentice-Hall.

3. Doherty, M. F., & Malone, M. F. (2001). *Conceptual Design of Distillation Systems*. McGraw-Hill.

4. Seader, J. D., Henley, E. J., & Roper, D. K. (2011). *Separation Process Principles*. Wiley.

---

# Distillation Batch - Modélisation de Rayleigh

Programme de modélisation de la **distillation discontinue (batch)** selon le modèle de Rayleigh, développé dans le cadre du cursus ENSGTI (2017).

## Description

Ce programme simule la distillation batch d'un mélange multi-constituants avec :

- **Équilibre liquide-vapeur** : Convention symétrique, approche γ/φ (gamma-phi)
- **Modèle thermodynamique** : NRTL (Non-Random Two-Liquid)
- **Modèle enthalpique** : Mélange idéal ou enthalpies d'excès
- **Résolution numérique** : Système algébrico-différentiel (DAE) par la méthode de Gear via l'intégrateur D.I.S.C.o®

## Structure du projet

| Fichier | Description |
|---------|-------------|
| `MAIN.f90` | Programme principal |
| `lecture.f90` | Lecture des données d'entrée |
| `NRTL.f90` | Calcul des coefficients d'activité (modèle NRTL) |
| `GEX.f90` | Calcul de l'énergie libre d'excès |
| `CALCULPSAT.f90` | Calcul des pressions de vapeur saturante |
| `CALCUL_TBULLE.f90` | Calcul de la température de bulle (Newton-Raphson) |
| `equilibre.f90` | Calcul des constantes d'équilibre K |
| `mHl.f90` | Calcul de l'enthalpie liquide |
| `mHv.f90` | Calcul de l'enthalpie vapeur |
| `calcul_cpliq.f90` | Calcul de la capacité calorifique liquide |
| `FX.f90` | Fonction résidu du système DAE |
| `DFDX.f90` | Jacobienne par rapport à X |
| `DFDXDOT.f90` | Jacobienne par rapport à Ẋ |
| `X.txt` | Fichier de données d'entrée |
| `libdisco_Mac.a` | Bibliothèque de l'intégrateur D.I.S.C.o (macOS) |

## Données d'entrée (X.txt)

Le fichier `X.txt` contient :
- Nombre de constituants
- Fractions molaires initiales (liquide et vapeur)
- Charge du bouilleur (kmol)
- Température initiale (K) et puissance (W)
- Pression (Pa)
- Propriétés des corps purs : T ébullition, enthalpies de vaporisation, Cp
- Coefficients de l'équation de pression de vapeur saturante
- Paramètres binaires NRTL (Cij et αij)

## Compilation

```bash
gfortran -o distillation *.f90 libdisco_Mac.a
```

## Exécution

```bash
./distillation
```

Le programme demande interactivement :
1. Le choix du modèle enthalpique (idéal ou excès)
2. La condition initiale (T = 300 K ou température de bulle)

## Résultats

Les résultats sont exportés dans `RESULTATS.xls` (format TSV) :
- Temps
- Charge du bouilleur
- Fractions molaires liquide (x1, x2, x3)
- Fractions molaires vapeur (y1, y2, y3)
- Température

## Exemple

Configuration par défaut : mélange ternaire **Chloroforme / Méthanol / Acétone**
- Composition initiale : 20% / 30% / 50%
- Pression : 101325 Pa (atmosphérique)
- Charge : 1 kmol
- Puissance : 40 kW

## Auteur

Projet réalisé à l'ENSGTI - 2017

## Licence

Usage académique

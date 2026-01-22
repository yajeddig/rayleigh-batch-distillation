# =============================================================================
# Rayleigh Batch Distillation - Makefile
# =============================================================================

# Fortran compiler
FC := gfortran
FFLAGS := -O2 -Wall -Wextra -fcheck=all

# Directories
FORTRAN_SRC := fortran/src
FORTRAN_LIB := fortran/lib
FORTRAN_BIN := fortran/bin

# Source files (order matters for dependencies)
SOURCES := $(FORTRAN_SRC)/lecture.f90 \
           $(FORTRAN_SRC)/NRTL.f90 \
           $(FORTRAN_SRC)/CALCULPSAT.f90 \
           $(FORTRAN_SRC)/equilibre.f90 \
           $(FORTRAN_SRC)/GEX.f90 \
           $(FORTRAN_SRC)/mHl.f90 \
           $(FORTRAN_SRC)/mHv.f90 \
           $(FORTRAN_SRC)/calcul_cpliq.f90 \
           $(FORTRAN_SRC)/CALCUL_TBULLE.f90 \
           $(FORTRAN_SRC)/FX.f90 \
           $(FORTRAN_SRC)/DFDX.f90 \
           $(FORTRAN_SRC)/DFDXDOT.f90 \
           $(FORTRAN_SRC)/MAIN.f90

# DISCO library
DISCO_LIB := $(FORTRAN_LIB)/libdisco_Mac.a

# Output binary
TARGET := $(FORTRAN_BIN)/distillation

# =============================================================================
# Targets
# =============================================================================

.PHONY: all build clean run python-install python-dev app test help

all: build

# Build Fortran binary
build: $(TARGET)

$(TARGET): $(SOURCES) $(DISCO_LIB)
	@mkdir -p $(FORTRAN_BIN)
	$(FC) $(FFLAGS) -o $@ $(SOURCES) $(DISCO_LIB)
	@echo "✓ Built $(TARGET)"

# Clean build artifacts
clean:
	rm -f $(TARGET)
	rm -f *.mod *.o
	rm -f RESULTATS.xls
	@echo "✓ Cleaned"

# Run simulation (for testing)
run: build
	cd $(FORTRAN_BIN) && ./distillation

# =============================================================================
# Python targets
# =============================================================================

# Install Python package with uv
python-install:
	uv pip install -e .
	@echo "✓ Python package installed"

# Install with dev dependencies
python-dev:
	uv pip install -e ".[dev]"
	@echo "✓ Python package installed (dev mode)"

# Run Streamlit app
app:
	uv run streamlit run app/streamlit_app.py

# Run tests
test:
	uv run pytest

# Lint code
lint:
	uv run ruff check src/ app/ tests/
	uv run mypy src/

# =============================================================================
# Development
# =============================================================================

# Full setup: build Fortran + install Python
setup: build python-dev
	@echo "✓ Full setup complete"

# Help
help:
	@echo "Rayleigh Batch Distillation"
	@echo ""
	@echo "Fortran targets:"
	@echo "  make build    - Compile Fortran code"
	@echo "  make clean    - Remove build artifacts"
	@echo "  make run      - Run Fortran binary (interactive)"
	@echo ""
	@echo "Python targets:"
	@echo "  make python-install  - Install Python package"
	@echo "  make python-dev      - Install with dev dependencies"
	@echo "  make app             - Run Streamlit app"
	@echo "  make test            - Run tests"
	@echo "  make lint            - Run linters"
	@echo ""
	@echo "Combined:"
	@echo "  make setup    - Full setup (Fortran + Python)"

"""Test configuration loading."""

from pathlib import Path

import pytest

from rayleigh.config import load_config, SimulationConfig


class TestConfigLoading:
    """Tests for configuration loading."""

    def test_load_default_config(self):
        """Test loading the default configuration file."""
        config_path = Path(__file__).parent.parent / "config" / "default.yaml"
        config = load_config(config_path)

        assert config.nc == 3
        assert config.pressure_Pa == 101325.0
        assert config.heat_duty_W == 40000.0
        assert len(config.components) == 3
        assert config.components[0].name == "chloroform"

    def test_composition_validation(self):
        """Test that invalid compositions are rejected."""
        config = SimulationConfig(x0=[0.5, 0.5, 0.5])  # Sum > 1
        
        with pytest.raises(ValueError, match="sum to 1.0"):
            config.validate()

    def test_negative_composition_rejected(self):
        """Test that negative compositions are rejected."""
        config = SimulationConfig(x0=[0.5, 0.6, -0.1])
        
        with pytest.raises(ValueError, match="non-negative"):
            config.validate()

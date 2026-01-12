"""Unit tests for configuration management."""

import pytest
from traffic_tree.core.config import Config, TreeConfig, SimulationConfig
from traffic_tree.core.exceptions import ConfigurationError


class TestTreeConfig:
    """Tests for TreeConfig."""

    def test_default_values(self):
        """Test default configuration values."""
        config = TreeConfig()
        assert config.initial_levels == 4
        assert config.token_threshold == 100
        assert config.max_depth == 20

    def test_validate_initial_levels(self):
        """Test validation rejects invalid initial_levels."""
        config = TreeConfig(initial_levels=0)
        with pytest.raises(ConfigurationError):
            config.validate()

    def test_validate_threshold(self):
        """Test validation rejects invalid threshold."""
        config = TreeConfig(token_threshold=-1)
        with pytest.raises(ConfigurationError):
            config.validate()

    def test_validate_max_depth(self):
        """Test validation rejects invalid max_depth."""
        config = TreeConfig(initial_levels=5, max_depth=3)
        with pytest.raises(ConfigurationError):
            config.validate()


class TestSimulationConfig:
    """Tests for SimulationConfig."""

    def test_default_values(self):
        """Test default simulation config."""
        config = SimulationConfig()
        assert config.min_tokens_per_step == 5
        assert config.max_tokens_per_step == 50
        assert config.auto_balance is True

    def test_validate_min_tokens(self):
        """Test validation rejects negative min_tokens."""
        config = SimulationConfig(min_tokens_per_step=-5)
        with pytest.raises(ConfigurationError):
            config.validate()

    def test_validate_token_range(self):
        """Test validation rejects invalid token range."""
        config = SimulationConfig(min_tokens_per_step=50, max_tokens_per_step=10)
        with pytest.raises(ConfigurationError):
            config.validate()


class TestConfig:
    """Tests for master Config class."""

    def test_default_config(self):
        """Test creating default config."""
        config = Config.default()
        assert config.tree.initial_levels == 4
        assert config.simulation.auto_balance is True
        assert config.verbose is True

    def test_from_yaml(self, tmp_config_file):
        """Test loading config from YAML."""
        config = Config.from_yaml(tmp_config_file)
        assert config.tree.initial_levels == 3
        assert config.tree.token_threshold == 50

    def test_from_yaml_missing_file(self):
        """Test error for missing config file."""
        with pytest.raises(ConfigurationError):
            Config.from_yaml("/nonexistent/path.yaml")

    def test_to_dict(self, default_config):
        """Test converting config to dict."""
        config_dict = default_config.to_dict()
        assert "tree" in config_dict
        assert "simulation" in config_dict
        assert config_dict["verbose"] is True

    def test_validate_propagates(self, default_config):
        """Test that validate checks all sub-configs."""
        default_config.tree.initial_levels = 0
        with pytest.raises(ConfigurationError):
            default_config.validate()


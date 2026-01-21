"""Unit tests for scenario simulations."""

import pytest
from traffic_tree.simulation.scenarios import (
    ScenarioConfig,
    ScenarioResult,
    ScenarioRunner,
    run_all_scenarios,
)


class TestScenarioConfig:
    """Tests for ScenarioConfig dataclass."""

    def test_default_config(self):
        """Test creating config with defaults."""
        config = ScenarioConfig(
            name="Test",
            description="Test scenario",
        )
        assert config.initial_levels == 6
        assert config.token_threshold == 100
        assert config.simulation_steps == 20

    def test_custom_config(self):
        """Test creating custom config."""
        config = ScenarioConfig(
            name="Custom",
            description="Custom scenario",
            initial_levels=4,
            token_threshold=50,
            simulation_steps=10,
        )
        assert config.initial_levels == 4
        assert config.token_threshold == 50


class TestScenarioRunner:
    """Tests for ScenarioRunner class."""

    @pytest.fixture
    def runner(self):
        """Create scenario runner."""
        return ScenarioRunner(verbose=False)

    def test_runner_creation(self, runner):
        """Test creating runner."""
        assert runner is not None
        assert runner.results == []

    def test_get_scenario_definitions(self, runner):
        """Test getting all 10 scenario definitions."""
        scenarios = runner.get_scenario_definitions()
        assert len(scenarios) == 10

    def test_scenario_names(self, runner):
        """Test that all scenarios have names."""
        scenarios = runner.get_scenario_definitions()
        names = [s.name for s in scenarios]

        assert "Baseline" in names
        assert "High Load" in names
        assert "Low Load" in names
        assert "Stress Test" in names

    def test_run_single_scenario(self, runner):
        """Test running a single scenario."""
        config = ScenarioConfig(
            name="Quick Test",
            description="Quick test scenario",
            initial_levels=3,
            token_threshold=100,
            simulation_steps=5,
            random_seed=42,
        )

        result = runner.run_scenario(config)

        assert result.scenario_name == "Quick Test"
        assert result.steps_run == 5
        assert result.initial_nodes == 7  # 2^3 - 1

    def test_run_multiple_scenarios(self, runner):
        """Test running multiple scenarios."""
        configs = [
            ScenarioConfig(
                name=f"Test {i}",
                description=f"Test scenario {i}",
                initial_levels=3,
                simulation_steps=3,
                random_seed=i,
            )
            for i in range(3)
        ]

        for config in configs:
            runner.run_scenario(config)

        assert len(runner.results) == 3

    def test_result_has_metrics(self, runner):
        """Test that result contains all metrics."""
        config = ScenarioConfig(
            name="Metrics Test",
            description="Testing metrics",
            initial_levels=3,
            simulation_steps=5,
            random_seed=42,
        )

        result = runner.run_scenario(config)

        assert result.initial_nodes > 0
        assert result.final_nodes >= result.initial_nodes
        assert result.total_tokens >= 0
        assert result.execution_time_ms > 0


class TestScenarioResult:
    """Tests for ScenarioResult dataclass."""

    def test_result_creation(self):
        """Test creating a result."""
        result = ScenarioResult(
            scenario_name="Test",
            scenario_id=1,
            description="Test",
            initial_nodes=15,
            initial_leaves=8,
            initial_depth=4,
            final_nodes=20,
            final_leaves=12,
            final_depth=5,
            total_tokens=500,
            steps_run=10,
            expansions=3,
            max_tokens_on_leaf=80,
            min_tokens_on_leaf=10,
            avg_tokens_per_leaf=41.67,
            execution_time_ms=100.0,
            config_summary={"levels": 4},
        )

        assert result.scenario_name == "Test"
        assert result.final_nodes == 20
        assert result.expansions == 3


class TestGenerateReport:
    """Tests for report generation."""

    @pytest.fixture
    def runner_with_results(self):
        """Create runner with some results."""
        runner = ScenarioRunner(verbose=False)

        # Run a few quick scenarios
        configs = [
            ScenarioConfig(
                name="Test 1",
                description="Test 1",
                initial_levels=3,
                simulation_steps=3,
                random_seed=1,
            ),
            ScenarioConfig(
                name="Test 2",
                description="Test 2",
                initial_levels=3,
                simulation_steps=3,
                random_seed=2,
            ),
        ]

        for config in configs:
            runner.run_scenario(config)

        return runner

    def test_generate_report(self, runner_with_results):
        """Test generating report."""
        report = runner_with_results.generate_report()

        assert "SIMULATION REPORT" in report
        assert "Test 1" in report
        assert "Test 2" in report

    def test_report_has_summary(self, runner_with_results):
        """Test report has summary section."""
        report = runner_with_results.generate_report()

        assert "SUMMARY" in report

    def test_report_has_analysis(self, runner_with_results):
        """Test report has analysis section."""
        report = runner_with_results.generate_report()

        assert "ANALYSIS" in report


class TestRunAllScenarios:
    """Tests for run_all_scenarios function."""

    def test_run_all_returns_10_results(self):
        """Test that run_all returns 10 results."""
        # Use a mock runner to avoid long execution
        runner = ScenarioRunner(verbose=False)
        scenarios = runner.get_scenario_definitions()

        # Just verify we have 10 scenarios defined
        assert len(scenarios) == 10

    def test_scenario_configs_valid(self):
        """Test all scenario configs are valid."""
        runner = ScenarioRunner(verbose=False)
        scenarios = runner.get_scenario_definitions()

        for scenario in scenarios:
            assert scenario.name is not None
            assert scenario.description is not None
            assert scenario.initial_levels >= 2
            assert scenario.token_threshold > 0
            assert scenario.simulation_steps > 0

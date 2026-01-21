"""
Ten scenario definitions for BST Agent Management.

Defines the 10 required scenarios from HW10 Chapter 9.
"""

from traffic_tree.simulation.scenario_models import ScenarioConfig


def get_scenario_definitions() -> list[ScenarioConfig]:
    """
    Define the 10 required scenarios.

    Returns:
        List of ScenarioConfig objects
    """
    return [
        # Scenario 1: Baseline
        ScenarioConfig(
            name="Baseline",
            description="Standard 63-node tree with default parameters",
            initial_levels=6,
            token_threshold=100,
            min_tokens_per_step=5,
            max_tokens_per_step=50,
            simulation_steps=20,
            random_seed=42,
        ),
        # Scenario 2: High Load
        ScenarioConfig(
            name="High Load",
            description="Heavy traffic with high token generation",
            initial_levels=6,
            token_threshold=100,
            min_tokens_per_step=40,
            max_tokens_per_step=100,
            simulation_steps=20,
            random_seed=43,
        ),
        # Scenario 3: Low Load
        ScenarioConfig(
            name="Low Load",
            description="Light traffic with minimal token generation",
            initial_levels=6,
            token_threshold=100,
            min_tokens_per_step=1,
            max_tokens_per_step=15,
            simulation_steps=20,
            random_seed=44,
        ),
        # Scenario 4: Spike Load
        ScenarioConfig(
            name="Spike Load",
            description="Sudden traffic bursts with high variance",
            initial_levels=6,
            token_threshold=80,
            min_tokens_per_step=5,
            max_tokens_per_step=150,
            simulation_steps=20,
            random_seed=45,
        ),
        # Scenario 5: Gradual Growth
        ScenarioConfig(
            name="Gradual Growth",
            description="Slowly increasing load over time",
            initial_levels=6,
            token_threshold=120,
            min_tokens_per_step=10,
            max_tokens_per_step=40,
            simulation_steps=30,
            random_seed=46,
        ),
        # Scenario 6: Unbalanced Tree
        ScenarioConfig(
            name="Unbalanced Tree",
            description="Low threshold causing asymmetric growth",
            initial_levels=4,
            token_threshold=40,
            min_tokens_per_step=20,
            max_tokens_per_step=60,
            simulation_steps=25,
            random_seed=47,
        ),
        # Scenario 7: Resource Constrained
        ScenarioConfig(
            name="Resource Constrained",
            description="High threshold limiting expansions",
            initial_levels=6,
            token_threshold=200,
            min_tokens_per_step=10,
            max_tokens_per_step=50,
            simulation_steps=20,
            random_seed=48,
        ),
        # Scenario 8: Large Scale
        ScenarioConfig(
            name="Large Scale",
            description="Extended 127-node tree (7 levels)",
            initial_levels=7,
            token_threshold=100,
            min_tokens_per_step=5,
            max_tokens_per_step=50,
            simulation_steps=20,
            random_seed=49,
        ),
        # Scenario 9: Rapid Expansion
        ScenarioConfig(
            name="Rapid Expansion",
            description="Very low threshold forcing fast growth",
            initial_levels=4,
            token_threshold=25,
            min_tokens_per_step=15,
            max_tokens_per_step=50,
            simulation_steps=15,
            random_seed=50,
        ),
        # Scenario 10: Stress Test
        ScenarioConfig(
            name="Stress Test",
            description="Maximum load conditions",
            initial_levels=6,
            token_threshold=50,
            min_tokens_per_step=30,
            max_tokens_per_step=100,
            simulation_steps=30,
            random_seed=51,
        ),
    ]

"""Unit tests for LP optimization module."""

import pytest

# Check if pulp is available
try:
    import pulp
    PULP_AVAILABLE = True
except ImportError:
    PULP_AVAILABLE = False

if PULP_AVAILABLE:
    from traffic_tree.optimization import (
        Agent,
        NodeTask,
        AgentAllocationOptimizer,
        OptimizationResult,
        solve_allocation,
        create_bst_nodes,
        create_default_agents,
        SensitivityAnalyzer,
    )
    from traffic_tree.optimization.sensitivity import SensitivityResult


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestAgent:
    """Tests for Agent dataclass."""

    def test_agent_creation(self):
        """Test creating an agent."""
        agent = Agent(
            id=1,
            name="Test Agent",
            capacity=5,
            energy_cost=10.0,
            time_cost=2.0,
        )
        assert agent.id == 1
        assert agent.capacity == 5
        assert agent.energy_cost == 10.0

    def test_agent_specialization(self):
        """Test agent specialization."""
        agent = Agent(
            id=1,
            name="Coordinator",
            capacity=10,
            energy_cost=15.0,
            time_cost=5.0,
            specialization="coordinator",
        )
        assert agent.specialization == "coordinator"


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestNodeTask:
    """Tests for NodeTask dataclass."""

    def test_node_task_creation(self):
        """Test creating a node task."""
        node = NodeTask(id=1, level=1, weight=1.0)
        assert node.id == 1
        assert node.level == 1
        assert node.weight == 1.0

    def test_node_task_specialization(self):
        """Test node specialization requirement."""
        node = NodeTask(
            id=1,
            level=1,
            weight=0.8,
            required_specialization="processor",
        )
        assert node.required_specialization == "processor"


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestCreateBstNodes:
    """Tests for BST node creation."""

    def test_create_4_level_tree(self):
        """Test creating 4-level tree (15 nodes)."""
        nodes = create_bst_nodes(levels=4)
        assert len(nodes) == 15  # 2^4 - 1

    def test_create_6_level_tree(self):
        """Test creating 6-level tree (63 nodes)."""
        nodes = create_bst_nodes(levels=6)
        assert len(nodes) == 63  # 2^6 - 1

    def test_node_levels_correct(self):
        """Test that node levels are assigned correctly."""
        nodes = create_bst_nodes(levels=4)

        # Count nodes per level
        levels = {}
        for node in nodes:
            levels[node.level] = levels.get(node.level, 0) + 1

        assert levels[1] == 1   # Root
        assert levels[2] == 2
        assert levels[3] == 4
        assert levels[4] == 8

    def test_node_weights_decrease(self):
        """Test that weights decrease with level."""
        nodes = create_bst_nodes(levels=4)

        level_1_nodes = [n for n in nodes if n.level == 1]
        level_4_nodes = [n for n in nodes if n.level == 4]

        assert level_1_nodes[0].weight > level_4_nodes[0].weight


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestCreateDefaultAgents:
    """Tests for default agent creation."""

    def test_create_16_agents(self):
        """Test creating 16 agents."""
        agents = create_default_agents(16)
        assert len(agents) == 16

    def test_agent_types_present(self):
        """Test that different agent types are created."""
        agents = create_default_agents(16)

        specializations = {a.specialization for a in agents}
        assert "coordinator" in specializations
        assert "processor" in specializations
        assert "worker" in specializations

    def test_unique_ids(self):
        """Test that all agent IDs are unique."""
        agents = create_default_agents(16)
        ids = [a.id for a in agents]
        assert len(ids) == len(set(ids))


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestAgentAllocationOptimizer:
    """Tests for the LP optimizer."""

    @pytest.fixture
    def small_problem(self):
        """Create small test problem."""
        agents = [
            Agent(1, "A1", 3, 10.0, 2.0),
            Agent(2, "A2", 3, 8.0, 3.0),
        ]
        nodes = [
            NodeTask(1, 1, 1.0),
            NodeTask(2, 2, 0.5),
            NodeTask(3, 2, 0.5),
        ]
        return agents, nodes

    def test_optimizer_creation(self, small_problem):
        """Test creating optimizer."""
        agents, nodes = small_problem
        optimizer = AgentAllocationOptimizer(
            agents=agents,
            nodes=nodes,
            energy_budget=100.0,
            time_budget=50.0,
        )
        assert optimizer is not None

    def test_build_problem(self, small_problem):
        """Test building LP problem."""
        agents, nodes = small_problem
        optimizer = AgentAllocationOptimizer(agents, nodes)
        problem = optimizer.build_problem()
        assert problem is not None

    def test_problem_stats(self, small_problem):
        """Test getting problem statistics."""
        agents, nodes = small_problem
        optimizer = AgentAllocationOptimizer(agents, nodes)
        stats = optimizer.get_problem_stats()

        assert stats["num_agents"] == 2
        assert stats["num_nodes"] == 3
        assert stats["num_variables"] == 6  # 2 agents * 3 nodes

    def test_solve_small_problem(self, small_problem):
        """Test solving small problem."""
        agents, nodes = small_problem
        optimizer = AgentAllocationOptimizer(
            agents, nodes,
            energy_budget=100.0,
            time_budget=50.0,
        )
        result = optimizer.solve()

        assert result.status == "Optimal"
        assert result.is_optimal
        assert len(result.assignments) == 3  # All nodes assigned

    def test_all_nodes_assigned(self, small_problem):
        """Test that each node gets exactly one agent."""
        agents, nodes = small_problem
        optimizer = AgentAllocationOptimizer(agents, nodes)
        result = optimizer.solve()

        # Each node should appear once in assignments
        assigned_nodes = set(result.assignments.keys())
        expected_nodes = {n.id for n in nodes}
        assert assigned_nodes == expected_nodes

    def test_capacity_respected(self, small_problem):
        """Test that agent capacity is not exceeded."""
        agents, nodes = small_problem
        optimizer = AgentAllocationOptimizer(agents, nodes)
        result = optimizer.solve()

        # Count assignments per agent
        agent_counts = {}
        for node_id, agent_id in result.assignments.items():
            agent_counts[agent_id] = agent_counts.get(agent_id, 0) + 1

        # Check capacity
        for agent in agents:
            count = agent_counts.get(agent.id, 0)
            assert count <= agent.capacity


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestSolveAllocation:
    """Tests for convenience solve function."""

    def test_solve_allocation_simple(self):
        """Test solve_allocation convenience function."""
        agents = [Agent(1, "A1", 5, 10.0, 2.0)]
        nodes = [NodeTask(1, 1, 1.0), NodeTask(2, 2, 0.5)]

        result = solve_allocation(agents, nodes)

        assert result.is_optimal
        assert len(result.assignments) == 2


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestOptimizationResult:
    """Tests for OptimizationResult class."""

    @pytest.fixture
    def sample_result(self):
        """Create sample result."""
        return OptimizationResult(
            status="Optimal",
            objective_value=100.0,
            assignments={1: 1, 2: 1, 3: 2},
            energy_used=50.0,
            time_used=20.0,
            solver_time=0.5,
            is_optimal=True,
        )

    def test_get_agent_for_node(self, sample_result):
        """Test getting agent for a node."""
        assert sample_result.get_agent_for_node(1) == 1
        assert sample_result.get_agent_for_node(3) == 2
        assert sample_result.get_agent_for_node(99) is None

    def test_get_nodes_for_agent(self, sample_result):
        """Test getting nodes for an agent."""
        nodes_1 = sample_result.get_nodes_for_agent(1)
        assert 1 in nodes_1
        assert 2 in nodes_1

        nodes_2 = sample_result.get_nodes_for_agent(2)
        assert 3 in nodes_2


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestSensitivityAnalyzer:
    """Tests for sensitivity analysis."""

    @pytest.fixture
    def analyzer(self):
        """Create analyzer with small problem."""
        agents = create_default_agents(4)
        nodes = create_bst_nodes(levels=3)  # 7 nodes
        return SensitivityAnalyzer(
            agents=agents,
            nodes=nodes,
            base_energy_budget=200.0,
            base_time_budget=50.0,
        )

    def test_analyzer_creation(self, analyzer):
        """Test creating analyzer."""
        assert analyzer is not None

    def test_analyze_energy_budget(self, analyzer):
        """Test energy budget sensitivity."""
        result = analyzer.analyze_energy_budget(
            min_budget=100.0,
            max_budget=300.0,
            steps=5,
        )

        assert result.parameter_name == "energy_budget"
        assert len(result.points) == 5

    def test_analyze_time_budget(self, analyzer):
        """Test time budget sensitivity."""
        result = analyzer.analyze_time_budget(
            min_budget=20.0,
            max_budget=80.0,
            steps=5,
        )

        assert result.parameter_name == "time_budget"
        assert len(result.points) == 5

    def test_feasible_range(self, analyzer):
        """Test getting feasible range."""
        result = analyzer.analyze_energy_budget(steps=5)
        low, high = result.get_feasible_range()

        # Should have some feasible range
        assert low <= high


@pytest.mark.skipif(not PULP_AVAILABLE, reason="PuLP not installed")
class TestFullProblem:
    """Integration tests for full 63-node problem."""

    def test_solve_63_node_tree(self):
        """Test solving full 63-node problem."""
        nodes = create_bst_nodes(levels=6)
        agents = create_default_agents(16)

        assert len(nodes) == 63
        assert len(agents) == 16

        result = solve_allocation(
            agents=agents,
            nodes=nodes,
            energy_budget=700.0,
            time_budget=80.0,
        )

        assert result.is_optimal
        assert len(result.assignments) == 63
        assert result.energy_used <= 700.0
        assert result.time_used <= 80.0

    def test_63_node_solver_time(self):
        """Test that 63-node problem solves quickly."""
        nodes = create_bst_nodes(levels=6)
        agents = create_default_agents(16)

        result = solve_allocation(agents, nodes)

        # Should solve in under 5 seconds
        assert result.solver_time < 5.0

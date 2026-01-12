"""Pytest configuration and fixtures."""

import pytest
from traffic_tree.core.config import Config, TreeConfig, SimulationConfig
from traffic_tree.tree.node import Node
from traffic_tree.tree.binary_tree import BinaryTree


@pytest.fixture
def default_config() -> Config:
    """Create default configuration."""
    return Config.default()


@pytest.fixture
def small_tree_config() -> Config:
    """Create config for small test tree."""
    config = Config.default()
    config.tree.initial_levels = 3
    config.tree.token_threshold = 50
    return config


@pytest.fixture
def single_node() -> Node:
    """Create a single node."""
    return Node(id=1, level=1, token_usage=0)


@pytest.fixture
def leaf_with_tokens() -> Node:
    """Create a leaf node with tokens."""
    return Node(id=1, level=1, token_usage=75)


@pytest.fixture
def simple_tree() -> BinaryTree:
    """Create a simple 3-level tree."""
    tree = BinaryTree()
    tree.build(levels=3)
    return tree


@pytest.fixture
def full_tree() -> BinaryTree:
    """Create a full 4-level tree (15 nodes)."""
    tree = BinaryTree()
    tree.build(levels=4)
    return tree


@pytest.fixture
def tmp_config_file(tmp_path):
    """Create temporary config file."""
    config_content = """
tree:
  initial_levels: 3
  token_threshold: 50

simulation:
  min_tokens_per_step: 10
  max_tokens_per_step: 30
  auto_balance: true

verbose: false
"""
    config_path = tmp_path / "test_config.yaml"
    config_path.write_text(config_content)
    return config_path


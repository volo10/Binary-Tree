"""Unit tests for Node class."""

import pytest
from traffic_tree.tree.node import Node


class TestNode:
    """Tests for Node dataclass."""

    def test_create_node(self):
        """Test basic node creation."""
        node = Node(id=1, level=1)
        assert node.id == 1
        assert node.level == 1
        assert node.token_usage == 0
        assert node.left is None
        assert node.right is None

    def test_is_leaf_true(self, single_node):
        """Test is_leaf for node without children."""
        assert single_node.is_leaf is True
        assert single_node.is_internal is False

    def test_is_leaf_false(self, single_node):
        """Test is_leaf for node with children."""
        single_node.left = Node(id=2, level=2)
        assert single_node.is_leaf is False
        assert single_node.is_internal is True

    def test_total_tokens_leaf(self, leaf_with_tokens):
        """Test total_tokens for leaf node."""
        assert leaf_with_tokens.total_tokens == 75

    def test_total_tokens_internal(self):
        """Test total_tokens sums children."""
        root = Node(id=1, level=1, token_usage=10)
        root.left = Node(id=2, level=2, token_usage=30)
        root.right = Node(id=3, level=2, token_usage=40)
        assert root.total_tokens == 80  # 10 + 30 + 40

    def test_subtree_depth_leaf(self, single_node):
        """Test subtree_depth for leaf."""
        assert single_node.subtree_depth == 1

    def test_subtree_depth_internal(self):
        """Test subtree_depth for internal node."""
        root = Node(id=1, level=1)
        root.left = Node(id=2, level=2)
        root.left.left = Node(id=3, level=3)
        root.right = Node(id=4, level=2)
        assert root.subtree_depth == 3

    def test_add_tokens(self, single_node):
        """Test adding tokens."""
        single_node.add_tokens(50)
        assert single_node.token_usage == 50
        single_node.add_tokens(25)
        assert single_node.token_usage == 75

    def test_add_tokens_negative_raises(self, single_node):
        """Test that negative tokens raise error."""
        with pytest.raises(ValueError):
            single_node.add_tokens(-10)

    def test_reset_tokens(self, leaf_with_tokens):
        """Test resetting tokens returns previous value."""
        previous = leaf_with_tokens.reset_tokens()
        assert previous == 75
        assert leaf_with_tokens.token_usage == 0

    def test_child_count(self):
        """Test child counting."""
        node = Node(id=1, level=1)
        assert node.child_count == 0
        
        node.left = Node(id=2, level=2)
        assert node.child_count == 1
        
        node.right = Node(id=3, level=2)
        assert node.child_count == 2

    def test_str_representation(self, single_node):
        """Test string representation."""
        assert "Node" in str(single_node)
        assert "Leaf" in str(single_node)


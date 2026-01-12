"""Unit tests for BinaryTree class."""

import pytest
from traffic_tree.tree.binary_tree import BinaryTree
from traffic_tree.tree.node import Node


class TestBinaryTree:
    """Tests for BinaryTree class."""

    def test_build_single_level(self):
        """Test building tree with one level."""
        tree = BinaryTree()
        tree.build(levels=1)
        assert tree.root is not None
        assert tree.root.is_leaf
        assert tree.node_count == 1

    def test_build_three_levels(self, simple_tree):
        """Test building 3-level tree."""
        # 3 levels = 1 + 2 + 4 = 7 nodes
        assert simple_tree.node_count == 7
        assert simple_tree.leaf_count == 4
        assert simple_tree.depth == 3

    def test_build_four_levels(self, full_tree):
        """Test building 4-level tree."""
        # 4 levels = 1 + 2 + 4 + 8 = 15 nodes
        assert full_tree.node_count == 15
        assert full_tree.leaf_count == 8
        assert full_tree.depth == 4

    def test_get_leaves(self, simple_tree):
        """Test getting all leaves."""
        leaves = simple_tree.get_leaves()
        assert len(leaves) == 4
        assert all(node.is_leaf for node in leaves)

    def test_get_all_nodes(self, simple_tree):
        """Test getting all nodes."""
        nodes = simple_tree.get_all_nodes()
        assert len(nodes) == 7

    def test_add_children(self):
        """Test adding children to leaf."""
        tree = BinaryTree()
        tree.build(levels=1)
        
        assert tree.root.is_leaf
        left, right = tree.add_children(tree.root)
        
        assert not tree.root.is_leaf
        assert tree.root.left == left
        assert tree.root.right == right
        assert left.level == 2
        assert right.level == 2

    def test_add_children_to_internal_raises(self, simple_tree):
        """Test that adding children to internal node raises."""
        with pytest.raises(ValueError):
            simple_tree.add_children(simple_tree.root)

    def test_node_ids_unique(self, full_tree):
        """Test that all node IDs are unique."""
        nodes = full_tree.get_all_nodes()
        ids = [node.id for node in nodes]
        assert len(ids) == len(set(ids))

    def test_parent_references(self, simple_tree):
        """Test that parent references are correct."""
        nodes = simple_tree.get_all_nodes()
        for node in nodes:
            if node.left:
                assert node.left.parent == node
            if node.right:
                assert node.right.parent == node

    def test_empty_tree_properties(self):
        """Test properties of empty tree."""
        tree = BinaryTree()
        assert tree.depth == 0
        assert tree.node_count == 0
        assert tree.leaf_count == 0
        assert tree.get_leaves() == []
        assert tree.get_all_nodes() == []


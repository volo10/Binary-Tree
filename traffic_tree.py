"""
Traffic Control Binary Tree Simulation

A 4-level binary tree (15 nodes) that simulates traffic control.
- Each leaf simulates token usage by randomly choosing numbers
- Tree auto-balances by adding branches below overloaded leaves
"""

import random
import time
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class Node:
    """A node in the traffic control tree."""
    id: int
    level: int
    token_usage: int = 0
    left: Optional['Node'] = None
    right: Optional['Node'] = None
    parent: Optional['Node'] = None
    
    @property
    def is_leaf(self) -> bool:
        """Check if this node is a leaf (no children)."""
        return self.left is None and self.right is None
    
    @property
    def total_tokens(self) -> int:
        """Get total tokens in this subtree."""
        if self.is_leaf:
            return self.token_usage
        left_tokens = self.left.total_tokens if self.left else 0
        right_tokens = self.right.total_tokens if self.right else 0
        return self.token_usage + left_tokens + right_tokens
    
    @property
    def subtree_depth(self) -> int:
        """Get the depth of this subtree."""
        if self.is_leaf:
            return 1
        left_depth = self.left.subtree_depth if self.left else 0
        right_depth = self.right.subtree_depth if self.right else 0
        return 1 + max(left_depth, right_depth)


class TrafficControlTree:
    """
    A self-balancing binary tree for traffic control simulation.
    
    The tree starts with 4 levels (15 nodes) and dynamically expands
    to balance token load across the tree.
    """
    
    def __init__(self, initial_levels: int = 4, token_threshold: int = 100):
        """
        Initialize the traffic control tree.
        
        Args:
            initial_levels: Number of initial tree levels (default 4 = 15 nodes)
            token_threshold: Token usage threshold that triggers branch expansion
        """
        self.token_threshold = token_threshold
        self.node_counter = 0
        self.root = self._build_tree(initial_levels)
        self.simulation_step = 0
        
    def _build_tree(self, levels: int, parent: Optional[Node] = None, current_level: int = 1) -> Optional[Node]:
        """Recursively build the initial binary tree."""
        if levels <= 0:
            return None
            
        self.node_counter += 1
        node = Node(id=self.node_counter, level=current_level, parent=parent)
        
        if levels > 1:
            node.left = self._build_tree(levels - 1, node, current_level + 1)
            node.right = self._build_tree(levels - 1, node, current_level + 1)
            
        return node
    
    def get_all_leaves(self, node: Optional[Node] = None) -> list[Node]:
        """Get all leaf nodes in the tree."""
        if node is None:
            node = self.root
            
        if node.is_leaf:
            return [node]
            
        leaves = []
        if node.left:
            leaves.extend(self.get_all_leaves(node.left))
        if node.right:
            leaves.extend(self.get_all_leaves(node.right))
        return leaves
    
    def get_all_nodes(self, node: Optional[Node] = None) -> list[Node]:
        """Get all nodes in the tree."""
        if node is None:
            node = self.root
            
        nodes = [node]
        if node.left:
            nodes.extend(self.get_all_nodes(node.left))
        if node.right:
            nodes.extend(self.get_all_nodes(node.right))
        return nodes
    
    def simulate_traffic(self):
        """
        Simulate one step of traffic - each leaf gets random token usage.
        """
        self.simulation_step += 1
        leaves = self.get_all_leaves()
        
        for leaf in leaves:
            # Random token usage between 5 and 50
            tokens = random.randint(5, 50)
            leaf.token_usage += tokens
            
    def balance_tree(self):
        """
        Balance the tree by adding branches below overloaded leaves.
        
        When a leaf exceeds the token threshold, it becomes an internal node
        and distributes its load to two new children.
        """
        leaves = self.get_all_leaves()
        balanced = False
        
        for leaf in leaves:
            if leaf.token_usage > self.token_threshold:
                balanced = True
                self._expand_leaf(leaf)
                
        return balanced
    
    def _expand_leaf(self, leaf: Node):
        """
        Expand a leaf node into an internal node with two children.
        The token usage is distributed between the new children.
        """
        # Create two new children
        self.node_counter += 1
        left_child = Node(
            id=self.node_counter,
            level=leaf.level + 1,
            parent=leaf,
            token_usage=leaf.token_usage // 2
        )
        
        self.node_counter += 1
        right_child = Node(
            id=self.node_counter,
            level=leaf.level + 1,
            parent=leaf,
            token_usage=leaf.token_usage - (leaf.token_usage // 2)
        )
        
        leaf.left = left_child
        leaf.right = right_child
        leaf.token_usage = 0  # Internal nodes don't hold tokens
        
    def get_tree_stats(self) -> dict:
        """Get statistics about the current tree state."""
        all_nodes = self.get_all_nodes()
        leaves = self.get_all_leaves()
        
        leaf_tokens = [leaf.token_usage for leaf in leaves]
        
        return {
            'total_nodes': len(all_nodes),
            'total_leaves': len(leaves),
            'total_tokens': sum(leaf_tokens),
            'avg_tokens_per_leaf': sum(leaf_tokens) / len(leaves) if leaves else 0,
            'max_tokens': max(leaf_tokens) if leaf_tokens else 0,
            'min_tokens': min(leaf_tokens) if leaf_tokens else 0,
            'tree_depth': self.root.subtree_depth if self.root else 0,
            'simulation_step': self.simulation_step
        }
    
    def print_tree(self, node: Optional[Node] = None, prefix: str = "", is_left: bool = True, is_root: bool = True):
        """Print a visual representation of the tree."""
        if node is None:
            node = self.root
            
        if node is None:
            print("Empty tree")
            return
            
        # Determine node display
        if node.is_leaf:
            node_str = f"🍃 Node {node.id} [Tokens: {node.token_usage}]"
            if node.token_usage > self.token_threshold * 0.8:
                node_str = f"🔴 Node {node.id} [Tokens: {node.token_usage}]"  # High usage
            elif node.token_usage > self.token_threshold * 0.5:
                node_str = f"🟡 Node {node.id} [Tokens: {node.token_usage}]"  # Medium usage
            else:
                node_str = f"🟢 Node {node.id} [Tokens: {node.token_usage}]"  # Low usage
        else:
            node_str = f"🔀 Node {node.id} [Total: {node.total_tokens}]"
        
        if is_root:
            print(f"🌳 {node_str}")
        else:
            connector = "├── " if is_left else "└── "
            print(f"{prefix}{connector}{node_str}")
        
        # Prepare prefix for children
        if is_root:
            child_prefix = ""
        else:
            child_prefix = prefix + ("│   " if is_left else "    ")
        
        # Print children
        children = []
        if node.left:
            children.append((node.left, True))
        if node.right:
            children.append((node.right, False))
            
        for i, (child, is_left_child) in enumerate(children):
            is_last = (i == len(children) - 1)
            self.print_tree(child, child_prefix, not is_last, is_root=False)
    
    def visualize_balance(self):
        """Visualize the token balance across the tree."""
        leaves = self.get_all_leaves()
        max_tokens = max(leaf.token_usage for leaf in leaves) if leaves else 1
        
        print("\n📊 Token Distribution Across Leaves:")
        print("=" * 60)
        
        for leaf in sorted(leaves, key=lambda x: x.id):
            bar_length = int((leaf.token_usage / max_tokens) * 40) if max_tokens > 0 else 0
            bar = "█" * bar_length + "░" * (40 - bar_length)
            status = "⚠️ " if leaf.token_usage > self.token_threshold else "  "
            print(f"{status}Node {leaf.id:3d}: [{bar}] {leaf.token_usage:4d} tokens")
        
        print("=" * 60)


def run_simulation(steps: int = 10, auto_balance: bool = True, delay: float = 0.5):
    """
    Run the traffic control simulation.
    
    Args:
        steps: Number of simulation steps to run
        auto_balance: Whether to auto-balance the tree
        delay: Delay between steps (seconds)
    """
    print("🚦 Traffic Control Binary Tree Simulation")
    print("=" * 60)
    
    tree = TrafficControlTree(initial_levels=4, token_threshold=100)
    
    print(f"\n📌 Initial Tree (4 levels, 15 nodes):")
    tree.print_tree()
    
    stats = tree.get_tree_stats()
    print(f"\n📈 Initial Stats: {stats['total_nodes']} nodes, {stats['total_leaves']} leaves")
    
    print(f"\n🔄 Starting simulation ({steps} steps)...")
    print("-" * 60)
    
    for step in range(1, steps + 1):
        print(f"\n⏱️  Step {step}:")
        
        # Simulate traffic
        tree.simulate_traffic()
        
        # Display current state
        tree.visualize_balance()
        
        # Check and balance if needed
        if auto_balance:
            balanced = tree.balance_tree()
            if balanced:
                print("\n⚖️  Tree rebalanced! New structure:")
                tree.print_tree()
        
        # Show stats
        stats = tree.get_tree_stats()
        print(f"\n📊 Stats: Nodes={stats['total_nodes']}, Leaves={stats['total_leaves']}, "
              f"Total Tokens={stats['total_tokens']}, Avg={stats['avg_tokens_per_leaf']:.1f}, "
              f"Depth={stats['tree_depth']}")
        
        if delay > 0 and step < steps:
            time.sleep(delay)
    
    print("\n" + "=" * 60)
    print("🏁 Simulation Complete!")
    print("\n📌 Final Tree Structure:")
    tree.print_tree()
    
    final_stats = tree.get_tree_stats()
    print(f"\n📈 Final Statistics:")
    print(f"   • Total Nodes: {final_stats['total_nodes']}")
    print(f"   • Total Leaves: {final_stats['total_leaves']}")
    print(f"   • Total Tokens: {final_stats['total_tokens']}")
    print(f"   • Average Tokens/Leaf: {final_stats['avg_tokens_per_leaf']:.2f}")
    print(f"   • Max Tokens on Leaf: {final_stats['max_tokens']}")
    print(f"   • Min Tokens on Leaf: {final_stats['min_tokens']}")
    print(f"   • Tree Depth: {final_stats['tree_depth']}")
    
    return tree


def interactive_mode():
    """Run in interactive mode where user controls simulation."""
    print("🚦 Traffic Control Binary Tree - Interactive Mode")
    print("=" * 60)
    
    tree = TrafficControlTree(initial_levels=4, token_threshold=100)
    
    while True:
        print("\n📋 Commands:")
        print("  [s] - Simulate one traffic step")
        print("  [b] - Balance tree")
        print("  [p] - Print tree")
        print("  [v] - Visualize token distribution")
        print("  [t] - Show statistics")
        print("  [r] - Reset tree")
        print("  [q] - Quit")
        
        choice = input("\nEnter command: ").strip().lower()
        
        if choice == 's':
            tree.simulate_traffic()
            print("✅ Traffic simulated")
            tree.visualize_balance()
        elif choice == 'b':
            balanced = tree.balance_tree()
            if balanced:
                print("✅ Tree balanced")
            else:
                print("ℹ️  No balancing needed")
            tree.print_tree()
        elif choice == 'p':
            tree.print_tree()
        elif choice == 'v':
            tree.visualize_balance()
        elif choice == 't':
            stats = tree.get_tree_stats()
            print(f"\n📊 Statistics:")
            for key, value in stats.items():
                print(f"   • {key}: {value}")
        elif choice == 'r':
            tree = TrafficControlTree(initial_levels=4, token_threshold=100)
            print("✅ Tree reset")
        elif choice == 'q':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Unknown command")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '-i':
        interactive_mode()
    else:
        # Run automatic simulation
        run_simulation(steps=8, auto_balance=True, delay=0.3)


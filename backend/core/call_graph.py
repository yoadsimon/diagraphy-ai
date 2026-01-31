"""
CallGraphBuilder - Build hierarchical function call graphs

Creates a graph showing which functions call which, organized by depth levels.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set
from collections import deque

from .analyzer import ModuleInfo, FunctionInfo, ClassInfo


@dataclass
class CallGraphNode:
    """A node in the call graph representing a function, class, or module."""
    node_id: str  # Format: "func::path::function_name"
    name: str
    node_type: str  # "function", "class", "method", "module"
    file_path: str
    code_snippet: str
    children: List[str] = field(default_factory=list)  # node_ids of functions this calls
    parent_id: Optional[str] = None  # containing module/class
    depth: int = -1  # distance from entry point (-1 = not calculated)
    docstring: Optional[str] = None


class CallGraphBuilder:
    """Builds a hierarchical call graph from analyzed modules."""
    
    def __init__(self):
        self.nodes: Dict[str, CallGraphNode] = {}
        self.function_name_to_node_id: Dict[str, str] = {}
    
    def build(self, modules: List[ModuleInfo]) -> Dict[str, CallGraphNode]:
        """
        Build call graph from analyzed modules.
        
        Args:
            modules: List of ModuleInfo from PythonAnalyzer
            
        Returns:
            Dictionary mapping node_id to CallGraphNode
        """
        # Phase 1: Create nodes for all functions
        self._create_nodes(modules)
        
        # Phase 2: Link parent-child relationships based on calls
        self._link_calls(modules)
        
        # Phase 3: Identify entry points and calculate depths
        entry_points = self._find_entry_points()
        if entry_points:
            self._calculate_depths(entry_points)
        
        return self.nodes
    
    def _create_nodes(self, modules: List[ModuleInfo]):
        """Create nodes for all functions and classes."""
        for module in modules:
            # Create module node
            module_path = module.file_path
            module_node_id = f"module::{module_path}"
            
            # Create function nodes
            for func in module.functions:
                node_id = f"func::{module_path}::{func.name}"
                node = CallGraphNode(
                    node_id=node_id,
                    name=func.name,
                    node_type="function",
                    file_path=func.file_path,
                    code_snippet=func.code_snippet,
                    parent_id=module_node_id,
                    docstring=func.docstring
                )
                self.nodes[node_id] = node
                self.function_name_to_node_id[func.name] = node_id
            
            # Create class and method nodes
            for cls in module.classes:
                class_node_id = f"class::{module_path}::{cls.name}"
                class_node = CallGraphNode(
                    node_id=class_node_id,
                    name=cls.name,
                    node_type="class",
                    file_path=cls.file_path,
                    code_snippet="",
                    parent_id=module_node_id
                )
                self.nodes[class_node_id] = class_node
                
                # Create method nodes
                for method in cls.methods:
                    method_node_id = f"method::{module_path}::{cls.name}.{method.name}"
                    method_node = CallGraphNode(
                        node_id=method_node_id,
                        name=method.name,
                        node_type="method",
                        file_path=method.file_path,
                        code_snippet=method.code_snippet,
                        parent_id=class_node_id,
                        docstring=method.docstring
                    )
                    self.nodes[method_node_id] = method_node
                    # Also add with method name for lookup
                    self.function_name_to_node_id[method.name] = method_node_id
    
    def _link_calls(self, modules: List[ModuleInfo]):
        """Link parent-child relationships based on function calls."""
        for module in modules:
            # Process module-level functions
            for func in module.functions:
                func_node_id = f"func::{module.file_path}::{func.name}"
                if func_node_id in self.nodes:
                    # Add children based on calls
                    for call_name in func.calls:
                        target_node_id = self.function_name_to_node_id.get(call_name)
                        if target_node_id and target_node_id not in self.nodes[func_node_id].children:
                            self.nodes[func_node_id].children.append(target_node_id)
            
            # Process class methods
            for cls in module.classes:
                for method in cls.methods:
                    method_node_id = f"method::{module.file_path}::{cls.name}.{method.name}"
                    if method_node_id in self.nodes:
                        # Add children based on calls
                        for call_name in method.calls:
                            target_node_id = self.function_name_to_node_id.get(call_name)
                            if target_node_id and target_node_id not in self.nodes[method_node_id].children:
                                self.nodes[method_node_id].children.append(target_node_id)
    
    def _find_entry_points(self) -> List[str]:
        """
        Find entry points (functions not called by others).
        
        Returns:
            List of node_ids that are entry points
        """
        # Collect all called functions
        called_functions: Set[str] = set()
        for node in self.nodes.values():
            called_functions.update(node.children)
        
        # Entry points are functions/methods not in the called set
        entry_points = []
        for node_id, node in self.nodes.items():
            if node.node_type in ("function", "method") and node_id not in called_functions:
                entry_points.append(node_id)
        
        return entry_points
    
    def _calculate_depths(self, entry_points: List[str]):
        """
        Calculate depth for all nodes using BFS from entry points.
        
        Args:
            entry_points: List of node_ids that are entry points
        """
        # BFS from all entry points
        queue = deque()
        visited = set()
        
        # Start from entry points at depth 0
        for entry_id in entry_points:
            if entry_id in self.nodes:
                self.nodes[entry_id].depth = 0
                queue.append(entry_id)
                visited.add(entry_id)
        
        # BFS traversal
        while queue:
            current_id = queue.popleft()
            current_node = self.nodes[current_id]
            current_depth = current_node.depth
            
            # Process children
            for child_id in current_node.children:
                if child_id in self.nodes:
                    child_node = self.nodes[child_id]
                    
                    # Update depth (use minimum depth if already visited)
                    if child_id not in visited:
                        child_node.depth = current_depth + 1
                        queue.append(child_id)
                        visited.add(child_id)
                    elif child_node.depth > current_depth + 1:
                        child_node.depth = current_depth + 1
    
    def get_node_by_name(self, function_name: str) -> Optional[CallGraphNode]:
        """
        Get a node by function name.
        
        Args:
            function_name: Name of the function to find
            
        Returns:
            CallGraphNode or None if not found
        """
        node_id = self.function_name_to_node_id.get(function_name)
        if node_id:
            return self.nodes.get(node_id)
        return None
    
    def get_entry_point(self, preferred_name: str = "main") -> Optional[CallGraphNode]:
        """
        Get the main entry point, preferring the specified name.
        
        Args:
            preferred_name: Preferred entry point name (default: "main")
            
        Returns:
            CallGraphNode or None if not found
        """
        # Try to find the preferred entry point
        node = self.get_node_by_name(preferred_name)
        if node and node.depth == 0:
            return node
        
        # Otherwise return any depth-0 node
        for node in self.nodes.values():
            if node.depth == 0 and node.node_type in ("function", "method"):
                return node
        
        return None

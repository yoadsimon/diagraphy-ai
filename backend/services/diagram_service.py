"""
DiagramService - High-level orchestrator for diagram generation

Coordinates the entire pipeline from code analysis to diagram generation.
"""

import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv

from backend.core.analyzer import PythonAnalyzer
from backend.core.call_graph import CallGraphBuilder
from backend.core.markdown_reader import MarkdownReader
from backend.core.ai_generator import AIGenerator
from backend.core.mermaid_builder import MermaidBuilder, DiagramPage


class DiagramService:
    """High-level service for generating code diagrams."""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize diagram service.
        
        Args:
            openai_api_key: OpenAI API key (if None, loads from environment)
        """
        # Load environment variables
        load_dotenv()
        
        # Initialize components
        self.analyzer = PythonAnalyzer()
        self.call_graph_builder = CallGraphBuilder()
        self.markdown_reader = MarkdownReader()
        self.ai_generator = AIGenerator(api_key=openai_api_key)
        self.mermaid_builder = MermaidBuilder(self.ai_generator)
    
    async def generate_diagrams(
        self,
        project_path: Path,
        entry_point: Optional[str] = None,
        max_depth: int = 2
    ) -> List[DiagramPage]:
        """
        Generate diagrams for a project.
        
        Args:
            project_path: Path to project directory
            entry_point: Entry point function name (default: auto-detect)
            max_depth: Maximum diagram depth (default: 2)
            
        Returns:
            List of DiagramPage objects
        """
        project_path = Path(project_path)
        
        # Step 1: Read markdown documentation
        print("Reading project documentation...")
        markdown_context = self.markdown_reader.read_project_markdown(project_path)
        
        # Step 2: Analyze Python code
        print("Analyzing Python code...")
        modules = self.analyzer.analyze_directory(project_path)
        
        if not modules:
            raise ValueError(f"No Python files found in {project_path}")
        
        # Step 3: Build call graph
        print("Building call graph...")
        call_graph = self.call_graph_builder.build(modules)
        
        if not call_graph:
            raise ValueError("Failed to build call graph")
        
        # Step 4: Determine entry point
        if entry_point:
            # Use specified entry point
            entry_node = self.call_graph_builder.get_node_by_name(entry_point)
            if not entry_node:
                raise ValueError(f"Entry point '{entry_point}' not found")
            entry_point_id = entry_node.node_id
        else:
            # Auto-detect entry point
            entry_node = self.call_graph_builder.get_entry_point()
            if not entry_node:
                raise ValueError("No entry point found. Please specify entry_point parameter.")
            entry_point_id = entry_node.node_id
            print(f"Auto-detected entry point: {entry_node.name}")
        
        # Step 5: Generate diagrams
        print(f"Generating diagrams (max depth: {max_depth})...")
        diagrams = await self.mermaid_builder.build_all_diagrams(
            call_graph=call_graph,
            entry_point=entry_point_id,
            markdown_context=markdown_context,
            max_depth=max_depth
        )
        
        print(f"Generated {len(diagrams)} diagrams successfully!")
        return diagrams
    
    def get_available_entry_points(self, project_path: Path) -> List[str]:
        """
        Get list of available entry points in a project.
        
        Args:
            project_path: Path to project directory
            
        Returns:
            List of function names that could be entry points
        """
        modules = self.analyzer.analyze_directory(project_path)
        call_graph = self.call_graph_builder.build(modules)
        
        # Find all depth-0 functions
        entry_points = []
        for node in call_graph.values():
            if node.depth == 0 and node.node_type in ("function", "method"):
                entry_points.append(node.name)
        
        return entry_points

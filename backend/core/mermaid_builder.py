"""
MermaidBuilder - Orchestrate multi-level diagram generation

Builds hierarchical diagrams with navigation links between levels.
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .ai_generator import AIGenerator, DiagramDescription
from .call_graph import CallGraphNode


@dataclass
class DiagramPage:
    """A single diagram page with navigation metadata."""
    page_id: str
    title: str
    description: str
    mermaid_code: str
    clickable_nodes: Dict[str, Dict] = field(default_factory=dict)  # node_name -> {target_page_id, node_id}
    depth: int = 0
    breadcrumb: List[str] = field(default_factory=list)
    parent_page_id: Optional[str] = None


class MermaidBuilder:
    """Orchestrates diagram generation across multiple depth levels."""
    
    def __init__(self, ai_generator: AIGenerator):
        """
        Initialize Mermaid builder.
        
        Args:
            ai_generator: AIGenerator instance for creating diagrams
        """
        self.ai_generator = ai_generator
        self.pages: Dict[str, DiagramPage] = {}
    
    async def build_all_diagrams(
        self,
        call_graph: Dict[str, CallGraphNode],
        entry_point: str,
        markdown_context: Dict,
        max_depth: int = 2
    ) -> List[DiagramPage]:
        """
        Build all diagrams starting from entry point.
        
        Args:
            call_graph: Dictionary of all call graph nodes
            entry_point: Node ID of the entry point
            markdown_context: Context from project documentation
            max_depth: Maximum depth to generate (default: 2)
            
        Returns:
            List of DiagramPage objects
        """
        self.pages = {}
        
        # Get entry node
        entry_node = call_graph.get(entry_point)
        if not entry_node:
            raise ValueError(f"Entry point {entry_point} not found in call graph")
        
        # Generate main diagram (depth 0)
        main_page = await self._generate_page(
            node=entry_node,
            call_graph=call_graph,
            markdown_context=markdown_context,
            depth=0,
            parent_page_id=None,
            breadcrumb=[]
        )
        
        # Generate sub-diagrams recursively
        await self._generate_child_pages(
            parent_page=main_page,
            call_graph=call_graph,
            markdown_context=markdown_context,
            current_depth=0,
            max_depth=max_depth
        )
        
        return list(self.pages.values())
    
    async def _generate_page(
        self,
        node: CallGraphNode,
        call_graph: Dict[str, CallGraphNode],
        markdown_context: Dict,
        depth: int,
        parent_page_id: Optional[str],
        breadcrumb: List[str]
    ) -> DiagramPage:
        """Generate a single diagram page."""
        
        # Create unique page ID
        page_id = f"page_{node.name}_{uuid.uuid4().hex[:8]}"
        
        # Get child nodes and generate summaries
        child_nodes = [call_graph[child_id] for child_id in node.children if child_id in call_graph]
        child_summaries = await self._generate_child_summaries(child_nodes)
        
        # Generate diagram description
        description = await self.ai_generator.generate_diagram_description(
            node=node,
            markdown_context=markdown_context,
            depth=depth,
            child_summaries=child_summaries
        )
        
        # Generate Mermaid code
        mermaid_code = await self.ai_generator.generate_mermaid_code(description)
        
        # Build clickable node mappings (will be filled when children are generated)
        clickable_nodes = {}
        
        # Create breadcrumb
        new_breadcrumb = breadcrumb + [description.title]
        
        # Create page
        page = DiagramPage(
            page_id=page_id,
            title=description.title,
            description=description.description,
            mermaid_code=mermaid_code,
            clickable_nodes=clickable_nodes,
            depth=depth,
            breadcrumb=new_breadcrumb,
            parent_page_id=parent_page_id
        )
        
        # Store clickable component names for later linking
        page._clickable_names = description.clickable_components  # Temporary attribute
        
        self.pages[page_id] = page
        return page
    
    async def _generate_child_pages(
        self,
        parent_page: DiagramPage,
        call_graph: Dict[str, CallGraphNode],
        markdown_context: Dict,
        current_depth: int,
        max_depth: int
    ):
        """Recursively generate child pages."""
        
        if current_depth >= max_depth:
            return
        
        # Get clickable component names from parent
        clickable_names = getattr(parent_page, '_clickable_names', [])
        
        # For each clickable component, find the node and generate a page
        for comp_name in clickable_names:
            # Find the node in call graph
            node = self._find_node_by_name(comp_name, call_graph)
            if not node:
                continue
            
            # Generate child page
            child_page = await self._generate_page(
                node=node,
                call_graph=call_graph,
                markdown_context=markdown_context,
                depth=current_depth + 1,
                parent_page_id=parent_page.page_id,
                breadcrumb=parent_page.breadcrumb
            )
            
            # Add to parent's clickable nodes
            parent_page.clickable_nodes[comp_name] = {
                'target_page_id': child_page.page_id,
                'node_id': node.node_id
            }
            
            # Recursively generate this child's children
            await self._generate_child_pages(
                parent_page=child_page,
                call_graph=call_graph,
                markdown_context=markdown_context,
                current_depth=current_depth + 1,
                max_depth=max_depth
            )
    
    async def _generate_child_summaries(self, child_nodes: List[CallGraphNode]) -> Dict[str, str]:
        """Generate summaries for all child nodes in parallel."""
        
        summaries = {}
        
        # Create tasks for parallel execution
        tasks = []
        for child_node in child_nodes:
            task = self.ai_generator.generate_function_summary(
                child_node.code_snippet,
                child_node.name
            )
            tasks.append((child_node.name, task))
        
        # Execute in parallel (with some limit to avoid overwhelming API)
        semaphore = asyncio.Semaphore(5)  # Max 5 concurrent requests
        
        async def bounded_task(name, task):
            async with semaphore:
                return name, await task
        
        results = await asyncio.gather(*[bounded_task(name, task) for name, task in tasks])
        
        for name, summary in results:
            summaries[name] = summary
        
        return summaries
    
    def _find_node_by_name(self, name: str, call_graph: Dict[str, CallGraphNode]) -> Optional[CallGraphNode]:
        """Find a node in the call graph by function name."""
        for node in call_graph.values():
            if node.name == name:
                return node
        return None

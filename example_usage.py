"""
Example: How to use Diagraphy-AI to generate diagrams from Python code.

This script demonstrates the basic usage of the DiagramService to analyze
a Python project and generate interactive flowchart diagrams.
"""

import asyncio
from pathlib import Path
from backend.services.diagram_service import DiagramService


async def generate_etl_diagrams():
    """Generate diagrams for the ETL example project."""
    
    print("Diagraphy-AI - Code Visualization Example")
    print("=" * 60)
    
    # Initialize the diagram service
    # API key is loaded from .env file automatically
    service = DiagramService()
    
    # Path to the project you want to analyze
    project_path = Path("examples/etl_pipeline")
    
    print(f"\nAnalyzing project: {project_path}")
    print("This will:")
    print("  1. Parse Python files with AST")
    print("  2. Build function call graph")
    print("  3. Extract context from README.md")
    print("  4. Generate diagrams with OpenAI")
    print("\n" + "-" * 60)
    
    # Generate diagrams
    # - entry_point: starting function (default: auto-detect)
    # - max_depth: how many levels to generate (0=main, 1=main+subs, 2=main+subs+subsubs)
    diagrams = await service.generate_diagrams(
        project_path=project_path,
        entry_point="main",  # or None to auto-detect
        max_depth=1  # Generate main + one level of sub-diagrams
    )
    
    # Display results
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"\nGenerated {len(diagrams)} diagrams:\n")
    
    for diagram in diagrams:
        print(f"📊 {diagram.title}")
        print(f"   Depth: {diagram.depth}")
        print(f"   Description: {diagram.description[:80]}...")
        print(f"   Clickable components: {', '.join(diagram.clickable_nodes.keys()) if diagram.clickable_nodes else 'None'}")
        print(f"   Mermaid code: {len(diagram.mermaid_code)} chars")
        print()
    
    # Show one complete Mermaid diagram
    main_diagram = diagrams[0]
    print("\n" + "=" * 60)
    print(f"Main Diagram: {main_diagram.title}")
    print("=" * 60)
    print("\nMermaid Code:")
    print(main_diagram.mermaid_code)
    print("\nYou can paste this into https://mermaid.live/ to visualize!")
    
    return diagrams


async def explore_any_project():
    """Example of analyzing any Python project."""
    
    service = DiagramService()
    
    # Point to any Python project
    project_path = Path("examples/etl_pipeline")  # Replace with your project
    
    # First, see what entry points are available
    print("Finding entry points...")
    entry_points = service.get_available_entry_points(project_path)
    print(f"Available entry points: {entry_points}")
    
    # Then generate diagrams from a specific entry point
    if entry_points:
        diagrams = await service.generate_diagrams(
            project_path=project_path,
            entry_point=entry_points[0],  # Use first entry point
            max_depth=2  # Go deeper
        )
        print(f"Generated {len(diagrams)} diagrams")


if __name__ == "__main__":
    # Run the example
    asyncio.run(generate_etl_diagrams())
    
    # Uncomment to try analyzing another project:
    # asyncio.run(explore_any_project())

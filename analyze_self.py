"""
Run Diagraphy-AI on its own codebase (dogfooding).
This will generate diagrams showing how Diagraphy-AI itself works.
"""

import asyncio
from pathlib import Path
from backend.services.diagram_service import DiagramService


async def main():
    print("🔄 Running Diagraphy-AI on itself...")
    print("=" * 60)
    
    # Initialize service
    service = DiagramService()
    
    # Generate diagrams for the DiagramService itself
    # This is the main entry point that orchestrates everything
    diagrams = await service.generate_diagrams(
        project_path=Path("backend"),
        entry_point="generate_diagrams",  # Main public method
        max_depth=2  # Go deeper to see all components
    )
    
    # Create output directory
    output_dir = Path("output/self_analysis")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n✅ Generated {len(diagrams)} diagrams")
    print(f"📁 Saving to {output_dir}/")
    print("=" * 60)
    
    # Save each diagram
    for i, diagram in enumerate(diagrams, 1):
        # Create filename from title
        filename = diagram.title.lower().replace(" ", "_").replace("/", "_")
        # Remove special characters
        filename = "".join(c for c in filename if c.isalnum() or c in "_-")
        filename = f"{i}_{filename}_depth{diagram.depth}.mmd"
        filepath = output_dir / filename
        
        # Save Mermaid code
        with open(filepath, 'w') as f:
            f.write(diagram.mermaid_code)
        
        print(f"\n{i}. {diagram.title}")
        print(f"   File: {filepath}")
        print(f"   Depth: {diagram.depth}")
        print(f"   Breadcrumb: {' > '.join(diagram.breadcrumb)}")
        print(f"   Description: {diagram.description[:100]}...")
        
        # Print the diagram
        print(f"\n   Mermaid Code:")
        print("   " + "-" * 56)
        for line in diagram.mermaid_code.split('\n')[:15]:  # First 15 lines
            print(f"   {line}")
        if len(diagram.mermaid_code.split('\n')) > 15:
            print("   ...")
        print("   " + "-" * 56)
    
    # Create HTML viewer
    html_path = output_dir / "viewer.html"
    create_html_viewer(diagrams, html_path)
    print(f"\n📊 Created HTML viewer: {html_path}")
    
    print("\n" + "=" * 60)
    print("✨ DONE!")
    print("=" * 60)
    print(f"\n📄 View diagrams:")
    print(f"   1. Open {html_path} in your browser")
    print(f"   2. Or paste .mmd files into https://mermaid.live/")
    print(f"   3. Or use VSCode Mermaid extension")
    print()


def create_html_viewer(diagrams, output_path: Path):
    """Create an HTML file with Mermaid viewer."""
    
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Diagraphy-AI Self-Analysis</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10.6.1/dist/mermaid.min.js"></script>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        .diagram-container {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .diagram-header {
            margin-bottom: 15px;
        }
        .diagram-title {
            font-size: 1.5em;
            color: #2c3e50;
            margin: 0;
        }
        .diagram-meta {
            color: #7f8c8d;
            font-size: 0.9em;
            margin: 5px 0;
        }
        .diagram-description {
            color: #34495e;
            font-size: 1em;
            margin: 10px 0;
            line-height: 1.6;
        }
        .breadcrumb {
            color: #3498db;
            font-size: 0.85em;
        }
        .mermaid {
            background: #fafafa;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 20px;
            margin-top: 15px;
        }
    </style>
</head>
<body>
    <h1>🎨 Diagraphy-AI Self-Analysis</h1>
    <p style="color: #7f8c8d;">How Diagraphy-AI visualizes its own architecture</p>
"""
    
    for i, diagram in enumerate(diagrams, 1):
        breadcrumb = " > ".join(diagram.breadcrumb)
        
        html += f"""
    <div class="diagram-container">
        <div class="diagram-header">
            <h2 class="diagram-title">{i}. {diagram.title}</h2>
            <div class="diagram-meta">Depth: {diagram.depth} | Breadcrumb: {breadcrumb}</div>
            <div class="diagram-description">{diagram.description}</div>
        </div>
        <div class="mermaid">
{diagram.mermaid_code}
        </div>
    </div>
"""
    
    html += """
    <script>
        mermaid.initialize({ 
            startOnLoad: true,
            theme: 'default',
            flowchart: { 
                useMaxWidth: true,
                htmlLabels: true,
                curve: 'basis'
            }
        });
    </script>
</body>
</html>
"""
    
    with open(output_path, 'w') as f:
        f.write(html)


if __name__ == "__main__":
    asyncio.run(main())

"""
Generate and save diagrams from the ETL example.
This will create output files you can view.
"""

import asyncio
from pathlib import Path
from backend.services.diagram_service import DiagramService


async def main():
    print("Generating diagrams from ETL example...")
    print("=" * 60)
    
    # Initialize service
    service = DiagramService()
    
    # Generate diagrams
    diagrams = await service.generate_diagrams(
        project_path=Path("examples/etl_pipeline"),
        entry_point="main",
        max_depth=1
    )
    
    # Create output directory
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    print(f"\n✅ Generated {len(diagrams)} diagrams")
    print(f"📁 Saving to {output_dir}/")
    print("=" * 60)
    
    # Save each diagram
    for i, diagram in enumerate(diagrams, 1):
        # Create filename from title
        filename = diagram.title.lower().replace(" ", "_").replace("/", "_")
        filename = f"{i}_{filename}_depth{diagram.depth}.mmd"
        filepath = output_dir / filename
        
        # Save Mermaid code
        with open(filepath, 'w') as f:
            f.write(diagram.mermaid_code)
        
        print(f"\n{i}. {diagram.title}")
        print(f"   File: {filepath}")
        print(f"   Depth: {diagram.depth}")
        print(f"   Description: {diagram.description[:80]}...")
        
        # Also print the diagram
        print(f"\n   Mermaid Code:")
        print("   " + "-" * 56)
        for line in diagram.mermaid_code.split('\n'):
            print(f"   {line}")
        print("   " + "-" * 56)
    
    # Create an HTML viewer file
    html_file = output_dir / "viewer.html"
    create_html_viewer(diagrams, html_file)
    
    print("\n" + "=" * 60)
    print("✨ DONE!")
    print("=" * 60)
    print(f"\n📄 View diagrams:")
    print(f"   1. Open {html_file} in your browser")
    print(f"   2. Or paste .mmd files into https://mermaid.live/")
    print(f"   3. Or use VSCode Mermaid extension")


def create_html_viewer(diagrams, output_path):
    """Create a simple HTML file to view all diagrams."""
    
    html = """<!DOCTYPE html>
<html>
<head>
    <title>Diagraphy-AI Output - ETL Pipeline</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            max-width: 1200px;
            margin: 40px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #007bff;
            padding-bottom: 10px;
        }
        .diagram-container {
            background: white;
            margin: 30px 0;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .diagram-title {
            color: #007bff;
            font-size: 24px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .diagram-meta {
            color: #666;
            font-size: 14px;
            margin-bottom: 15px;
        }
        .diagram-description {
            color: #555;
            margin-bottom: 20px;
            line-height: 1.6;
        }
        .mermaid {
            background: #fafafa;
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 20px;
            margin-top: 20px;
        }
        .breadcrumb {
            background: #e9ecef;
            padding: 10px 15px;
            border-radius: 4px;
            margin-bottom: 15px;
            font-size: 14px;
            color: #495057;
        }
    </style>
</head>
<body>
    <h1>🎨 Diagraphy-AI Output</h1>
    <p style="color: #666;">Generated diagrams for: <strong>ETL Pipeline Example</strong></p>
"""
    
    for i, diagram in enumerate(diagrams, 1):
        html += f"""
    <div class="diagram-container">
        <div class="diagram-title">{i}. {diagram.title}</div>
        <div class="diagram-meta">
            Depth: {diagram.depth} | 
            Breadcrumb: {' > '.join(diagram.breadcrumb)}
        </div>
        <div class="diagram-description">{diagram.description}</div>
        <div class="mermaid">
{diagram.mermaid_code}
        </div>
    </div>
"""
    
    html += """
    <script>
        mermaid.initialize({ startOnLoad: true, theme: 'default' });
    </script>
</body>
</html>
"""
    
    with open(output_path, 'w') as f:
        f.write(html)
    
    print(f"\n📊 Created HTML viewer: {output_path}")


if __name__ == "__main__":
    asyncio.run(main())

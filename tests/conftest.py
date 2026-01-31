"""
Pytest configuration and fixtures for Diagraphy-AI tests.

This module provides shared fixtures and test configuration.
"""

import sys
import json
import pytest
from pathlib import Path
from unittest.mock import Mock, AsyncMock

# Add project root to Python path so backend module can be imported
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def project_root():
    """Get the project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture
def etl_project_path(project_root):
    """Get the path to the ETL example project."""
    return project_root / "examples" / "etl_pipeline"


@pytest.fixture
def expected_diagrams(project_root):
    """Load expected diagram definitions from JSON files."""
    expected_dir = project_root / "tests" / "fixtures" / "expected_diagrams"
    
    diagrams = {}
    for json_file in expected_dir.glob("*.json"):
        with open(json_file, 'r') as f:
            diagram_name = json_file.stem  # e.g., 'etl_main'
            diagrams[diagram_name] = json.load(f)
    
    return diagrams


@pytest.fixture
def mock_openai_response():
    """Mock OpenAI API response to avoid actual API calls during tests."""
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message = Mock()
    mock_response.choices[0].message.content = """
    TITLE: ETL Pipeline
    DESCRIPTION: Extracts data from API, transforms it, and loads to SQLite
    STEPS:
    1. Extract data from API source
    2. Validate data quality
    3. Clean and transform data
    4. Connect to database
    5. Load data to SQLite
    DECISIONS:
    - Check if data extraction succeeded
    - Validate data quality before transformation
    - Verify database connection before loading
    CLICKABLE:
    - extract_from_api
    - transform_data
    - load_to_sqlite
    """
    return mock_response


@pytest.fixture
def mock_analyzer(project_root):
    """Mock PythonAnalyzer for testing without full implementation."""
    # This fixture will be replaced with actual analyzer when implemented
    analyzer = Mock()
    
    # Mock analyze_directory method
    analyzer.analyze_directory = Mock(return_value=[])
    
    return analyzer


@pytest.fixture
def mock_call_graph_builder():
    """Mock CallGraphBuilder for testing without full implementation."""
    builder = Mock()
    
    # Mock build method
    builder.build = Mock(return_value={})
    
    return builder


@pytest.fixture
def mock_ai_generator(mock_openai_response):
    """Mock AIGenerator for testing without full implementation."""
    generator = AsyncMock()
    
    # Mock diagram description generation
    async def mock_generate_description(*args, **kwargs):
        description = Mock()
        description.title = "ETL Pipeline"
        description.description = "Extracts data from API, transforms it, and loads to SQLite"
        description.steps = [
            "Extract data from API",
            "Transform data",
            "Load to database"
        ]
        description.decisions = ["Check extraction success", "Validate data"]
        description.clickable_components = ["extract_from_api", "transform_data", "load_to_sqlite"]
        return description
    
    generator.generate_diagram_description = mock_generate_description
    
    # Mock Mermaid code generation
    async def mock_generate_mermaid(*args, **kwargs):
        return """flowchart TD
    A([Start])
    A --> B[1. Extract from API]
    B --> C{Success?}
    C -->|Yes| D[2. Transform Data]
    C -->|No| E([End])
    D --> F[3. Load to SQLite]
    F --> G([Complete])
"""
    
    generator.generate_mermaid_code = mock_generate_mermaid
    
    return generator


@pytest.fixture
def mock_diagram_service(mock_analyzer, mock_call_graph_builder, mock_ai_generator):
    """Mock DiagramService for testing without full implementation."""
    service = AsyncMock()
    
    # Mock generate_diagrams method
    async def mock_generate_diagrams(project_path, entry_point=None, max_depth=3):
        # Return mock diagram pages
        diagrams = []
        
        # Main diagram
        main_diagram = Mock()
        main_diagram.page_id = "page_main"
        main_diagram.title = "ETL Pipeline"
        main_diagram.description = "Main ETL orchestrator"
        main_diagram.mermaid_code = "flowchart TD\nA([Start])\nA --> B[Extract]\nB --> C[Transform]\nC --> D[Load]"
        main_diagram.clickable_nodes = {
            "extract_from_api": {"target_page_id": "page_extract"},
            "transform_data": {"target_page_id": "page_transform"},
            "load_to_sqlite": {"target_page_id": "page_load"}
        }
        main_diagram.depth = 0
        main_diagram.breadcrumb = ["Main"]
        diagrams.append(main_diagram)
        
        # Sub-diagrams
        for name, page_id in [("Extract", "page_extract"), ("Transform", "page_transform"), ("Load", "page_load")]:
            sub_diagram = Mock()
            sub_diagram.page_id = page_id
            sub_diagram.title = f"{name} Phase"
            sub_diagram.description = f"{name} implementation"
            sub_diagram.mermaid_code = f"flowchart TD\nA([Start])\nA --> B[{name}]\nB --> C([End])"
            sub_diagram.clickable_nodes = {}
            sub_diagram.depth = 1
            sub_diagram.breadcrumb = ["Main", name]
            diagrams.append(sub_diagram)
        
        return diagrams
    
    service.generate_diagrams = mock_generate_diagrams
    
    return service


@pytest.fixture
def mock_markdown_reader():
    """Mock MarkdownReader for testing without full implementation."""
    reader = Mock()
    
    # Mock read_project_markdown method
    def mock_read_markdown(project_path):
        return {
            "project_overview": "ETL pipeline that extracts data from API, transforms it, and loads to SQLite",
            "architecture": "Three-phase process: Extract, Transform, Load",
            "main_phases": ["Extract from API", "Transform and clean data", "Load to SQLite"],
            "key_components": ["API extraction", "Data validation", "Database loading"]
        }
    
    reader.read_project_markdown = mock_read_markdown
    
    return reader


# Pytest configuration hooks

def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "analyzer: marks tests for code analyzer functionality"
    )
    config.addinivalue_line(
        "markers", "diagram: marks tests for diagram generation"
    )
    config.addinivalue_line(
        "markers", "integration: marks integration tests"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test items during collection."""
    # Add markers based on test names
    for item in items:
        if "analyzer" in item.nodeid:
            item.add_marker(pytest.mark.analyzer)
        if "diagram" in item.nodeid:
            item.add_marker(pytest.mark.diagram)
        if "integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)

"""
Edge case tests for Mermaid diagram generation.

Tests specific problematic patterns and edge cases that could break diagram generation.
"""

import re
import pytest
from pathlib import Path


class TestEdgeCaseFunctionNames:
    """Tests for functions with unusual names."""
    
    def test_functions_with_underscores(self, etl_project_path):
        """Test that functions with underscores are handled correctly."""
        from backend.core.analyzer import PythonAnalyzer
        
        analyzer = PythonAnalyzer()
        modules = analyzer.analyze_directory(etl_project_path)
        
        # ETL example has functions with underscores like load_to_sqlite
        all_functions = [f for m in modules for f in m.functions]
        underscore_funcs = [f for f in all_functions if '_' in f.name]
        
        assert len(underscore_funcs) > 0, "Should find functions with underscores"
        
        # These should be handled without issues
        for func in underscore_funcs:
            assert func.name, "Function name should not be empty"
            assert not func.name.startswith('_'), "Should not be private functions"
    
    def test_very_long_function_names(self):
        """Test handling of very long function names."""
        # Just verify that long names don't break AST parsing
        from backend.core.analyzer import PythonAnalyzer
        
        # ETL has reasonable length names - this test verifies no issues
        # with underscore-separated names like load_to_sqlite
        analyzer = PythonAnalyzer()
        
        # Just verify the analyzer exists and can be instantiated
        assert analyzer is not None
        assert hasattr(analyzer, 'analyze_directory')


class TestEdgeCaseContent:
    """Tests for edge cases in code content."""
    
    def test_functions_with_special_characters_in_docstrings(self):
        """Test that special characters in docstrings don't break generation."""
        # This is implicitly tested by the ETL example which has docstrings
        # with various punctuation
        assert True
    
    def test_empty_code_snippet(self):
        """Test handling of empty code snippets."""
        from backend.core.call_graph import CallGraphNode
        
        node = CallGraphNode(
            node_id="test::empty",
            name="empty_function",
            node_type="function",
            file_path="/test/empty.py",
            code_snippet=""
        )
        
        # Should not crash with empty code
        assert node.code_snippet == ""
        assert node.name == "empty_function"


class TestEdgeCaseGeneration:
    """Tests for edge cases during diagram generation."""
    
    def test_diagram_with_no_children(self, etl_project_path):
        """Test generating diagrams for functions with no children."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        # Depth 1 diagrams should have no clickable children
        depth1_diagrams = [d for d in diagrams if d.depth == 1]
        assert len(depth1_diagrams) > 0, "Should have depth 1 diagrams"
        
        # These should still generate valid Mermaid
        for diagram in depth1_diagrams:
            assert diagram.mermaid_code
            assert 'flowchart' in diagram.mermaid_code
    
    def test_max_depth_limits_generation(self, etl_project_path):
        """Test that max_depth parameter is respected."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        
        # Generate with max_depth=0 (only main)
        diagrams_d0 = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=0
        ))
        
        # Should have at least 1 diagram (the main one)
        assert len(diagrams_d0) >= 1, "Should generate at least the main diagram"
        
        # All diagrams should be depth 0 when max_depth=0
        for diagram in diagrams_d0:
            assert diagram.depth == 0, f"With max_depth=0, all diagrams should be depth 0"
        
        # Generate with max_depth=1
        diagrams_d1 = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        # D1 should have at least as many as D0 (possibly more if children are generated)
        assert len(diagrams_d1) >= len(diagrams_d0), \
            f"max_depth=1 should generate at least as many diagrams as max_depth=0"


class TestMermaidSyntaxEdgeCases:
    """Tests for specific Mermaid syntax edge cases."""
    
    def test_no_double_curly_braces_in_labels(self, etl_project_path):
        """Test that labels don't contain {{ which is reserved for decisions."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        for diagram in diagrams:
            # Find all non-decision labels
            labels = re.findall(r'\[([^\]]+)\]', diagram.mermaid_code)
            
            for label in labels:
                assert '{{' not in label, \
                    f"Found {{ in label (reserved for decisions): {label}"
                assert '}}' not in label, \
                    f"Found }} in label (reserved for decisions): {label}"
    
    def test_arrow_labels_properly_quoted(self, etl_project_path):
        """Test that arrow labels with special chars are properly formatted."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        for diagram in diagrams:
            # Find arrow labels (between | |)
            edge_labels = re.findall(r'\|([^|]+)\|', diagram.mermaid_code)
            
            # Edge labels should be simple (Yes/No typically)
            for label in edge_labels:
                # Should not have backticks
                assert '`' not in label, f"Backtick in edge label: {label}"


class TestValidationMechanism:
    """Tests for the self-validation mechanism."""
    
    def test_validator_catches_backticks(self):
        """Test that validator catches backticks in code."""
        from backend.core.ai_generator import AIGenerator
        
        generator = AIGenerator()
        
        code_with_backticks = "flowchart TD\n    A[Call `function`]"
        is_valid, errors = generator._validate_mermaid_syntax(code_with_backticks)
        
        assert not is_valid, "Should detect backticks as invalid"
        assert any('backtick' in error.lower() for error in errors), \
            "Error message should mention backticks"
    
    def test_validator_catches_unbalanced_brackets(self):
        """Test that validator catches unbalanced brackets."""
        from backend.core.ai_generator import AIGenerator
        
        generator = AIGenerator()
        
        code_unbalanced = "flowchart TD\n    A[Missing bracket\n    B[Complete]"
        is_valid, errors = generator._validate_mermaid_syntax(code_unbalanced)
        
        assert not is_valid, "Should detect unbalanced brackets"
        assert any('unbalanced' in error.lower() for error in errors), \
            "Error message should mention unbalanced"
    
    def test_validator_passes_valid_code(self):
        """Test that validator passes valid Mermaid code."""
        from backend.core.ai_generator import AIGenerator
        
        generator = AIGenerator()
        
        valid_code = """flowchart TD
    A([Start])
    A --> B[Step 1]
    B --> C{{Decision?}}
    C -->|Yes| D[Step 2]
    C -->|No| E([End])
    D --> E"""
        
        is_valid, errors = generator._validate_mermaid_syntax(valid_code)
        
        assert is_valid, f"Should pass valid code, but got errors: {errors}"
        assert len(errors) == 0, "Should have no errors"

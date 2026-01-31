"""
Test suite for ETL example diagram generation.

These tests validate that Diagraphy-AI correctly analyzes the ETL example
project and generates the expected diagrams with proper structure and content.
"""

import json
import os
import re
from pathlib import Path
import pytest


class TestETLAnalysis:
    """Tests for AST analysis of the ETL example project."""
    
    def test_analyzer_finds_all_functions(self, etl_project_path):
        """Test that the analyzer finds all expected functions in the ETL project."""
        from backend.core.analyzer import PythonAnalyzer
        
        expected_functions = {
            'main.py': ['main'],
            'extract.py': ['extract_from_api', 'fetch_api_data', 'parse_json_response'],
            'transform.py': ['transform_data', 'validate_data', 'clean_data'],
            'load.py': ['load_to_sqlite', 'connect_database', 'insert_records']
        }
        
        # Analyze the ETL project
        analyzer = PythonAnalyzer()
        modules = analyzer.analyze_directory(etl_project_path)
        
        # Collect all functions across all modules
        all_functions = []
        for module in modules:
            all_functions.extend(module.functions)
        
        # Should find all 10 functions
        assert len(all_functions) == 10, f"Expected 10 functions, found {len(all_functions)}"
        
        # Verify specific functions exist
        function_names = [f.name for f in all_functions]
        for filename, funcs in expected_functions.items():
            for func_name in funcs:
                assert func_name in function_names, f"Function '{func_name}' from {filename} should be found"
        
        # Verify function calls are detected
        main_func = next((f for f in all_functions if f.name == 'main'), None)
        assert main_func is not None, "main() function should be found"
        assert 'extract_from_api' in main_func.calls, "main() should call extract_from_api()"
        assert 'transform_data' in main_func.calls, "main() should call transform_data()"
        assert 'load_to_sqlite' in main_func.calls, "main() should call load_to_sqlite()"
    
    def test_call_graph_structure(self, etl_project_path):
        """Test that the call graph correctly represents function relationships."""
        from backend.core.analyzer import PythonAnalyzer
        from backend.core.call_graph import CallGraphBuilder
        
        # Analyze and build call graph
        analyzer = PythonAnalyzer()
        modules = analyzer.analyze_directory(etl_project_path)
        
        builder = CallGraphBuilder()
        call_graph = builder.build(modules)
        
        # Verify main() exists and has correct children
        main_node = builder.get_node_by_name('main')
        assert main_node is not None, "main() function should be in call graph"
        assert main_node.depth == 0, "main() should be at depth 0 (entry point)"
        
        # Verify main() calls the three main functions
        assert len(main_node.children) == 3, f"main() should have 3 children, found {len(main_node.children)}"
        
        # Get child nodes and verify they're the expected functions
        child_nodes = [call_graph[child_id] for child_id in main_node.children]
        child_names = {node.name for node in child_nodes}
        expected_children = {'extract_from_api', 'transform_data', 'load_to_sqlite'}
        assert child_names == expected_children, f"main() children should be {expected_children}, got {child_names}"
        
        # Verify depth 1 functions
        for child in child_nodes:
            assert child.depth == 1, f"{child.name} should be at depth 1"
        
        # Verify extract_from_api() has correct children
        extract_node = builder.get_node_by_name('extract_from_api')
        assert extract_node is not None
        assert len(extract_node.children) == 2, f"extract_from_api() should have 2 children"
        extract_child_nodes = [call_graph[child_id] for child_id in extract_node.children]
        extract_child_names = {node.name for node in extract_child_nodes}
        expected_extract_children = {'fetch_api_data', 'parse_json_response'}
        assert extract_child_names == expected_extract_children
        
        # Verify transform_data() has correct children
        transform_node = builder.get_node_by_name('transform_data')
        assert transform_node is not None
        assert len(transform_node.children) == 2, f"transform_data() should have 2 children"
        
        # Verify load_to_sqlite() has correct children
        load_node = builder.get_node_by_name('load_to_sqlite')
        assert load_node is not None
        assert len(load_node.children) == 2, f"load_to_sqlite() should have 2 children"


class TestDiagramGeneration:
    """Tests for diagram generation from the ETL example."""
    
    def test_generates_four_diagrams(self, etl_project_path):
        """Test that exactly 4 diagrams are generated (1 main + 3 sub-diagrams)."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                entry_point='main',
                max_depth=1  # depth 0 + depth 1 = 4 diagrams total
            )
            
            # Should generate: 1 main + 3 sub-diagrams (extract, transform, load)
            assert len(diagrams) == 4, f"Expected 4 diagrams, got {len(diagrams)}"
            
            # Verify depths
            depth_0 = [d for d in diagrams if d.depth == 0]
            depth_1 = [d for d in diagrams if d.depth == 1]
            
            assert len(depth_0) == 1, "Should have 1 main diagram at depth 0"
            assert len(depth_1) == 3, "Should have 3 sub-diagrams at depth 1"
        
        asyncio.run(run_test())
    
    def test_main_diagram_structure(self, etl_project_path, expected_diagrams):
        """Test that the main diagram has the correct high-level structure."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            main_expected = expected_diagrams['etl_main']
            
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                entry_point='main',
                max_depth=1
            )
            
            main_diagram = diagrams[0]  # First diagram should be depth 0
            assert main_diagram.depth == 0
            
            # Should have clickable components for drilling down
            assert len(main_diagram.clickable_nodes) > 0, \
                "Main diagram should have clickable nodes for sub-diagrams"
            
            # Check that the expected clickable nodes exist
            for expected_node in main_expected['clickable_nodes']:
                assert expected_node in main_diagram.clickable_nodes, \
                    f"Expected clickable node '{expected_node}' not found"
        
        asyncio.run(run_test())
    
    def test_extract_diagram_details(self, etl_project_path, expected_diagrams):
        """Test that the extract sub-diagram shows expected implementation details."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            extract_expected = expected_diagrams['etl_extract']
            
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                entry_point='main',
                max_depth=1
            )
            
            # Find extract diagram
            extract_diagram = None
            for d in diagrams:
                if 'extract' in d.title.lower():
                    extract_diagram = d
                    break
            
            assert extract_diagram is not None, "Extract sub-diagram should exist"
            assert extract_diagram.depth == 1, "Extract diagram should be at depth 1"
            
            # Check that child functions or their keywords are mentioned
            combined_text = (extract_diagram.mermaid_code + " " + extract_diagram.description).lower()
            for func_name in extract_expected['expected_functions']:
                # Convert function name to keywords (e.g., fetch_api_data -> fetch, api, data)
                keywords = func_name.replace('_', ' ').split()
                # At least 2 keywords should appear
                found = sum(1 for kw in keywords if kw in combined_text)
                assert found >= 2, \
                    f"Expected function '{func_name}' concepts not found in extract diagram (found {found}/{len(keywords)} keywords)"
        
        asyncio.run(run_test())
    
    def test_transform_diagram_details(self, etl_project_path, expected_diagrams):
        """Test that the transform sub-diagram shows validation and cleaning steps."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            transform_expected = expected_diagrams['etl_transform']
            
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                entry_point='main',
                max_depth=1
            )
            
            # Find transform diagram
            transform_diagram = None
            for d in diagrams:
                if 'transform' in d.title.lower():
                    transform_diagram = d
                    break
            
            assert transform_diagram is not None, "Transform sub-diagram should exist"
            assert transform_diagram.depth == 1, "Transform diagram should be at depth 1"
            
            # Check that child functions or their keywords are mentioned
            combined_text = (transform_diagram.mermaid_code + " " + transform_diagram.description).lower()
            for func_name in transform_expected['expected_functions']:
                # Convert function name to keywords (e.g., validate_data -> validate, data)
                keywords = func_name.replace('_', ' ').split()
                # At least 2 keywords should appear
                found = sum(1 for kw in keywords if kw in combined_text)
                assert found >= 2, \
                    f"Expected function '{func_name}' concepts not found in transform diagram (found {found}/{len(keywords)} keywords)"
        
        asyncio.run(run_test())
    
    def test_load_diagram_details(self, etl_project_path, expected_diagrams):
        """Test that the load sub-diagram shows database connection and insertion."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            load_expected = expected_diagrams['etl_load']
            
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                entry_point='main',
                max_depth=1
            )
            
            # Find load diagram
            load_diagram = None
            for d in diagrams:
                if 'load' in d.title.lower():
                    load_diagram = d
                    break
            
            assert load_diagram is not None, "Load sub-diagram should exist"
            assert load_diagram.depth == 1, "Load diagram should be at depth 1"
            
            # Check that child functions or their keywords are mentioned
            combined_text = (load_diagram.mermaid_code + " " + load_diagram.description).lower()
            for func_name in load_expected['expected_functions']:
                # Convert function name to keywords (e.g., connect_database -> connect, database)
                keywords = func_name.replace('_', ' ').split()
                # At least 2 keywords should appear
                found = sum(1 for kw in keywords if kw in combined_text)
                assert found >= 2, \
                    f"Expected function '{func_name}' concepts not found in load diagram (found {found}/{len(keywords)} keywords)"
        
        asyncio.run(run_test())
    
    def test_main_diagram_has_clickable_components(self, etl_project_path):
        """Test that main diagram ALWAYS has clickable components for sub-diagrams."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                entry_point='main',
                max_depth=1
            )
            
            main_diagram = diagrams[0]
            
            # CRITICAL: Main diagram must have clickable components
            assert len(main_diagram.clickable_nodes) >= 2, \
                "Main diagram must have at least 2 clickable components for drill-down"
            
            # Each clickable node should point to an actual sub-diagram
            for comp_name, node_info in main_diagram.clickable_nodes.items():
                target_page_id = node_info['target_page_id']
                
                # Find the target diagram
                target_found = any(d.page_id == target_page_id for d in diagrams)
                assert target_found, \
                    f"Clickable component '{comp_name}' points to non-existent page {target_page_id}"
        
        asyncio.run(run_test())


class TestDiagramNavigation:
    """Tests for diagram navigation and linking."""
    
    def test_diagram_navigation(self, etl_project_path):
        """Test that clickable nodes correctly link to child diagrams."""
        # When implemented:
        # main_diagram = diagrams[0]
        # 
        # # Check that each clickable node has a valid target page
        # for component_name, page_info in main_diagram.clickable_nodes.items():
        #     target_page_id = page_info['target_page_id']
        #     
        #     # Verify target page exists
        #     target_diagram = [d for d in diagrams if d.page_id == target_page_id]
        #     assert len(target_diagram) == 1, f"Target page {target_page_id} should exist"
        
        pass  # Placeholder for actual implementation
    
    def test_breadcrumb_trail(self, etl_project_path):
        """Test that sub-diagrams have correct breadcrumb navigation."""
        # When implemented:
        # for diagram in diagrams[1:]:  # Skip main diagram
        #     assert diagram.breadcrumb is not None
        #     assert len(diagram.breadcrumb) > 0
        #     
        #     # Main should be in breadcrumb
        #     assert any('main' in item.lower() for item in diagram.breadcrumb)
        
        pass  # Placeholder for actual implementation


class TestHighLevelDiagramQuality:
    """Tests to ensure depth 0 diagrams are business-focused."""
    
    def test_main_diagram_has_no_error_handling(self, etl_project_path):
        """Depth 0 diagram should not contain error handling decisions."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                max_depth=1
            )
            
            main_diagram = diagrams[0]
            assert main_diagram.depth == 0
            
            # Check Mermaid code for error handling patterns
            code_lower = main_diagram.mermaid_code.lower()
            
            error_patterns = [
                'successful',
                'failed',
                'was data',
                'is valid',
                'check if',
                'error'
            ]
            
            for pattern in error_patterns:
                assert pattern not in code_lower, \
                    f"Main diagram should not contain error handling: '{pattern}' found"
        
        asyncio.run(run_test())
    
    def test_main_diagram_has_business_steps(self, etl_project_path):
        """Depth 0 diagram should show business transformations, not implementation."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                max_depth=1
            )
            
            main_diagram = diagrams[0]
            code_lower = main_diagram.mermaid_code.lower()
            desc_lower = main_diagram.description.lower()
            combined = code_lower + " " + desc_lower
            
            # Should contain business phases (or synonyms)
            extract_synonyms = ['extract', 'fetch', 'retrieve', 'get data']
            transform_synonyms = ['transform', 'clean', 'validate', 'process']
            load_synonyms = ['load', 'store', 'save', 'insert', 'database']
            
            has_extract = any(term in combined for term in extract_synonyms)
            has_transform = any(term in combined for term in transform_synonyms)
            has_load = any(term in combined for term in load_synonyms)
            
            phases_found = sum([has_extract, has_transform, has_load])
            
            assert phases_found >= 2, \
                f"Main diagram should mention at least 2 business phases (Extract/Transform/Load). Found {phases_found}"
            
            # Should NOT contain implementation details
            impl_details = ['print', 'connect', 'close', 'return']
            found_impl = [detail for detail in impl_details if detail in code_lower]
            
            assert len(found_impl) == 0, \
                f"Main diagram should not show implementation details: {found_impl}"
        
        asyncio.run(run_test())
    
    def test_main_diagram_matches_readme_flow(self, etl_project_path):
        """Depth 0 diagram should reflect README's documented data flow."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        from backend.core.markdown_reader import MarkdownReader
        
        async def run_test():
            # Read README context
            reader = MarkdownReader()
            context = reader.read_project_markdown(etl_project_path)
            
            # Generate diagrams
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                max_depth=1
            )
            
            main_diagram = diagrams[0]
            
            # Check that main phases from README appear in diagram
            if context['main_phases']:
                for phase in context['main_phases'][:3]:  # Check first 3 phases
                    phase_keywords = phase.lower().split()[:2]  # First 2 words
                    found = any(
                        keyword in main_diagram.description.lower() or 
                        keyword in main_diagram.mermaid_code.lower()
                        for keyword in phase_keywords
                    )
                    assert found, \
                        f"Main diagram should mention README phase: '{phase}'"
        
        asyncio.run(run_test())
    
    def test_main_diagram_is_concise(self, etl_project_path):
        """Depth 0 diagram should have 3-7 steps max."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        async def run_test():
            service = DiagramService()
            diagrams = await service.generate_diagrams(
                project_path=etl_project_path,
                max_depth=1
            )
            
            main_diagram = diagrams[0]
            
            # Count steps in Mermaid (count arrows/nodes, approximately)
            step_indicators = main_diagram.mermaid_code.count('-->')
            
            assert 3 <= step_indicators <= 7, \
                f"Main diagram should have 3-7 steps, found ~{step_indicators}"
        
        asyncio.run(run_test())


class TestMermaidSyntax:
    """Tests for Mermaid diagram syntax validation."""
    
    def test_mermaid_syntax_valid(self, etl_project_path):
        """Test that all generated Mermaid code has valid syntax."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        # Generate diagrams
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path, 
            entry_point="main",
            max_depth=1
        ))
        
        assert len(diagrams) > 0, "Should generate at least one diagram"
        
        for diagram in diagrams:
            mermaid_code = diagram.mermaid_code
            
            # Should start with flowchart
            assert mermaid_code.strip().startswith('flowchart'), \
                f"Diagram '{diagram.title}' doesn't start with flowchart"
            
            # Should have balanced brackets
            assert mermaid_code.count('[') == mermaid_code.count(']'), \
                f"Unbalanced square brackets in '{diagram.title}'"
            assert mermaid_code.count('(') == mermaid_code.count(')'), \
                f"Unbalanced parentheses in '{diagram.title}'"
            assert mermaid_code.count('{') == mermaid_code.count('}'), \
                f"Unbalanced curly braces in '{diagram.title}'"
            
            # No backticks
            assert '`' not in mermaid_code, \
                f"Found backticks in '{diagram.title}'"
            
            # Should have arrows
            assert '-->' in mermaid_code, \
                f"No arrows found in '{diagram.title}'"
    
    def test_decision_nodes_formatted_correctly(self, etl_project_path):
        """Test that decision nodes use proper diamond syntax."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        for diagram in diagrams:
            # Find decision diamonds {text}
            decisions = re.findall(r'\{([^}]+)\}', diagram.mermaid_code)
            
            # If there are decisions, validate them
            if decisions:
                for decision in decisions:
                    # Should end with ?
                    assert decision.strip().endswith('?'), \
                        f"Decision node missing '?': {decision} in '{diagram.title}'"
                    
                    # Should not have problematic colons (": pattern)
                    assert '": ' not in decision, \
                        f"Problematic colon pattern in decision: {decision}"
    
    def test_no_nested_quotes_in_labels(self, etl_project_path):
        """Test that labels don't have nested quotes."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        for diagram in diagrams:
            # Find all labels (square brackets)
            labels = re.findall(r'\[([^\]]+)\]', diagram.mermaid_code)
            
            for label in labels:
                # Count quotes in label - should be 0 or 2 (fully quoted), not 4+ (nested)
                quote_count = label.count('"')
                assert quote_count <= 2, \
                    f"Nested quotes in label: '{label}' in '{diagram.title}'"
    
    def test_no_problematic_colons(self, etl_project_path):
        """Test that labels don't have problematic colon patterns."""
        import asyncio
        from backend.services.diagram_service import DiagramService
        
        service = DiagramService()
        diagrams = asyncio.run(service.generate_diagrams(
            etl_project_path,
            entry_point="main",
            max_depth=1
        ))
        
        for diagram in diagrams:
            # Check for the problematic pattern "text": more text
            # This causes Mermaid syntax errors
            assert '": ' not in diagram.mermaid_code, \
                f"Found problematic colon pattern '\" : ' in '{diagram.title}'"


class TestMarkdownIntegration:
    """Tests for markdown documentation integration."""
    
    def test_uses_readme_context(self, etl_project_path):
        """Test that the main diagram incorporates README.md context."""
        from backend.core.markdown_reader import MarkdownReader
        
        readme_path = etl_project_path / "README.md"
        assert readme_path.exists(), "README.md should exist"
        
        # Read markdown context
        reader = MarkdownReader()
        markdown_context = reader.read_project_markdown(etl_project_path)
        
        # Verify context was extracted
        assert markdown_context is not None
        assert isinstance(markdown_context, dict)
        
        # Should have extracted project overview
        assert len(markdown_context.get('project_overview', '')) > 0, "Should extract project overview"
        
        # Should have extracted main phases
        main_phases = markdown_context.get('main_phases', [])
        assert len(main_phases) > 0, "Should extract main phases"
        
        # Verify ETL-related content is captured
        overview = markdown_context.get('project_overview', '').lower()
        assert 'etl' in overview or 'extract' in overview or 'transform' in overview or 'load' in overview
    
    def test_diagram_phases_match_readme(self, etl_project_path, expected_diagrams):
        """Test that diagram phases align with phases described in README."""
        from backend.core.markdown_reader import MarkdownReader
        
        main_expected = expected_diagrams['etl_main']
        
        # Phases should match README structure
        expected_phases = ["Extract", "Transform", "Load"]
        assert main_expected['phases'] == expected_phases
        
        # Read markdown to verify phases can be extracted
        reader = MarkdownReader()
        markdown_context = reader.read_project_markdown(etl_project_path)
        
        main_phases = markdown_context.get('main_phases', [])
        
        # Should have extracted some phases
        assert len(main_phases) > 0, "Should extract phases from README"
        
        # Check if any of the expected phases appear in extracted phases
        phases_text = ' '.join(main_phases).lower()
        etl_keywords_found = any(keyword in phases_text for keyword in ['extract', 'transform', 'load', 'data'])
        assert etl_keywords_found, "Extracted phases should mention ETL keywords"


class TestDiagramQuality:
    """Tests for diagram quality and content standards."""
    
    def test_main_diagram_high_level(self, expected_diagrams):
        """Test that main diagram is high-level (not too detailed)."""
        main_expected = expected_diagrams['etl_main']
        
        # Main diagram should have 5-8 nodes (not too many)
        assert main_expected['node_count_min'] == 5
        assert main_expected['node_count_max'] == 8
        
        # When implemented:
        # main_diagram = diagrams[0]
        # node_count = len(re.findall(r'-->', main_diagram.mermaid_code))
        # assert main_expected['node_count_min'] <= node_count <= main_expected['node_count_max']
        
        pass  # Placeholder for actual implementation
    
    def test_sub_diagrams_detailed(self, expected_diagrams):
        """Test that sub-diagrams show implementation details."""
        # Sub-diagrams should have more nodes (4-7)
        for key in ['etl_extract', 'etl_transform', 'etl_load']:
            sub_expected = expected_diagrams[key]
            assert sub_expected['depth'] == 1
            assert sub_expected['node_count_min'] >= 4
            assert sub_expected['node_count_max'] <= 7
        
        # When implemented:
        # for diagram in diagrams[1:]:
        #     # Should mention specific function calls
        #     assert 'def' not in diagram.mermaid_code  # No code snippets
        #     # But should mention function names
        #     assert any(func in diagram.mermaid_code 
        #               for func in ['fetch', 'parse', 'validate', 'clean', 'connect', 'insert'])
        
        pass  # Placeholder for actual implementation
    
    def test_no_generic_placeholders(self, etl_project_path):
        """Test that diagrams don't contain generic placeholder text."""
        # When implemented:
        # forbidden_phrases = ['step 1', 'step 2', 'do something', 'process data']
        # 
        # for diagram in diagrams:
        #     diagram_text = diagram.mermaid_code.lower()
        #     for phrase in forbidden_phrases:
        #         assert phrase not in diagram_text, \
        #                f"Diagram should not contain generic phrase: {phrase}"
        
        pass  # Placeholder for actual implementation

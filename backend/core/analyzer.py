"""
PythonAnalyzer - AST-based Python code analysis

Extracts functions, classes, and function calls from Python source files.
"""

import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class FunctionInfo:
    """Information about a function extracted from Python code."""
    name: str
    file_path: str
    line_number: int
    docstring: Optional[str] = None
    calls: List[str] = field(default_factory=list)
    code_snippet: str = ""


@dataclass
class ClassInfo:
    """Information about a class extracted from Python code."""
    name: str
    file_path: str
    line_number: int
    methods: List[FunctionInfo] = field(default_factory=list)


@dataclass
class ModuleInfo:
    """Information about a Python module (file)."""
    file_path: str
    functions: List[FunctionInfo] = field(default_factory=list)
    classes: List[ClassInfo] = field(default_factory=list)


class _CallVisitor(ast.NodeVisitor):
    """AST visitor to extract function calls from a function body."""
    
    def __init__(self):
        self.calls = []
    
    def visit_Call(self, node):
        """Visit a function call node."""
        # Extract function name from various call patterns
        if isinstance(node.func, ast.Name):
            # Simple call: function_name()
            self.calls.append(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            # Method call: obj.method()
            self.calls.append(node.func.attr)
        
        self.generic_visit(node)


class _FileAnalyzer(ast.NodeVisitor):
    """AST visitor to extract functions and classes from a module."""
    
    def __init__(self, file_path: str, source_code: str):
        self.file_path = file_path
        self.source_code = source_code
        self.source_lines = source_code.split('\n')
        self.functions = []
        self.classes = []
        self.current_class = None
    
    def visit_FunctionDef(self, node):
        """Visit a function definition."""
        # Extract function information
        func_info = FunctionInfo(
            name=node.name,
            file_path=self.file_path,
            line_number=node.lineno,
            docstring=ast.get_docstring(node),
            calls=[],
            code_snippet=self._get_code_snippet(node)
        )
        
        # Extract function calls
        call_visitor = _CallVisitor()
        call_visitor.visit(node)
        func_info.calls = call_visitor.calls
        
        # Add to appropriate list
        if self.current_class:
            self.current_class.methods.append(func_info)
        else:
            self.functions.append(func_info)
        
        self.generic_visit(node)
    
    def visit_AsyncFunctionDef(self, node):
        """Visit an async function definition (treat same as regular function)."""
        self.visit_FunctionDef(node)
    
    def visit_ClassDef(self, node):
        """Visit a class definition."""
        class_info = ClassInfo(
            name=node.name,
            file_path=self.file_path,
            line_number=node.lineno,
            methods=[]
        )
        
        # Visit class body with context
        old_class = self.current_class
        self.current_class = class_info
        self.generic_visit(node)
        self.current_class = old_class
        
        self.classes.append(class_info)
    
    def _get_code_snippet(self, node, max_lines=50):
        """Extract code snippet for a node."""
        try:
            start = node.lineno - 1
            # Find the end line (approximate by looking ahead)
            end = start + max_lines
            
            # Try to find actual function end by looking for next def/class
            for i in range(start + 1, min(len(self.source_lines), start + 100)):
                line = self.source_lines[i].strip()
                if line.startswith('def ') or line.startswith('class ') or line.startswith('async def '):
                    end = i
                    break
            
            snippet = '\n'.join(self.source_lines[start:end])
            return snippet
        except Exception:
            return ""


class PythonAnalyzer:
    """Analyzes Python source code to extract structure and relationships."""
    
    def __init__(self):
        self.skip_dirs = {'__pycache__', '.git', '.venv', 'venv', 'env', 'node_modules', '.pytest_cache'}
    
    def analyze_directory(self, path: Path) -> List[ModuleInfo]:
        """
        Analyze all Python files in a directory.
        
        Args:
            path: Path to directory to analyze
            
        Returns:
            List of ModuleInfo objects, one per Python file
        """
        path = Path(path)
        modules = []
        
        # Find all Python files
        for py_file in path.rglob('*.py'):
            # Skip files in excluded directories
            if any(skip_dir in py_file.parts for skip_dir in self.skip_dirs):
                continue
            
            # Analyze the file
            module_info = self.analyze_file(py_file)
            if module_info:
                modules.append(module_info)
        
        return modules
    
    def analyze_file(self, file_path: Path) -> Optional[ModuleInfo]:
        """
        Analyze a single Python file.
        
        Args:
            file_path: Path to Python file
            
        Returns:
            ModuleInfo object or None if parsing fails
        """
        try:
            # Read source code
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # Parse with AST
            tree = ast.parse(source_code, filename=str(file_path))
            
            # Extract information
            analyzer = _FileAnalyzer(str(file_path), source_code)
            analyzer.visit(tree)
            
            # Create ModuleInfo
            module_info = ModuleInfo(
                file_path=str(file_path),
                functions=analyzer.functions,
                classes=analyzer.classes
            )
            
            return module_info
            
        except SyntaxError as e:
            print(f"Syntax error in {file_path}: {e}")
            return None
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None

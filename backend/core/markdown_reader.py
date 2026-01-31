"""
MarkdownReader - Extract documentation context from markdown files

Parses README and other documentation to guide diagram generation.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class MarkdownContext:
    """Structured context extracted from markdown documentation."""
    project_overview: str = ""
    architecture: str = ""
    main_phases: List[str] = field(default_factory=list)
    data_flow: str = ""
    key_components: List[str] = field(default_factory=list)


class MarkdownReader:
    """Reads and extracts structured information from markdown documentation."""
    
    def __init__(self):
        self.markdown_files = ['README.md', 'ARCHITECTURE.md', 'DESIGN.md', 'OVERVIEW.md']
    
    def read_project_markdown(self, project_path: Path) -> Dict:
        """
        Read markdown files from a project and extract structured context.
        
        Args:
            project_path: Path to project directory
            
        Returns:
            Dictionary with extracted context
        """
        project_path = Path(project_path)
        context = MarkdownContext()
        
        # Find and read markdown files
        for md_file in self.markdown_files:
            file_path = project_path / md_file
            if file_path.exists():
                self._parse_markdown_file(file_path, context)
        
        # Convert to dictionary for compatibility
        return {
            'project_overview': context.project_overview,
            'architecture': context.architecture,
            'main_phases': context.main_phases,
            'data_flow': context.data_flow,
            'key_components': context.key_components
        }
    
    def _parse_markdown_file(self, file_path: Path, context: MarkdownContext):
        """Parse a single markdown file and update context."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract sections
            self._extract_overview(content, context)
            self._extract_architecture(content, context)
            self._extract_phases(content, context)
            self._extract_data_flow(content, context)
            self._extract_components(content, context)
            
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
    
    def _extract_overview(self, content: str, context: MarkdownContext):
        """Extract project overview from content."""
        # Look for Overview section
        patterns = [
            r'##\s*Overview\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Purpose\s*\n+(.*?)(?=\n##|\Z)',
            r'#\s*.*?\n+(.*?)(?=\n##|\Z)',  # First paragraph after title
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                overview = match.group(1).strip()
                # Clean up and get first paragraph
                paragraphs = [p.strip() for p in overview.split('\n\n') if p.strip()]
                if paragraphs:
                    context.project_overview = paragraphs[0]
                    break
    
    def _extract_architecture(self, content: str, context: MarkdownContext):
        """Extract architecture description from content."""
        patterns = [
            r'##\s*Architecture\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Design\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Structure\s*\n+(.*?)(?=\n##|\Z)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                arch_text = match.group(1).strip()
                # Get first meaningful paragraph
                paragraphs = [p.strip() for p in arch_text.split('\n\n') if p.strip() and not p.startswith('```')]
                if paragraphs:
                    context.architecture = paragraphs[0]
                    break
    
    def _extract_phases(self, content: str, context: MarkdownContext):
        """Extract main phases/steps from content."""
        # Look for numbered lists or bullet points describing phases
        
        # Try to find "Main Phases" or similar sections
        phase_patterns = [
            r'##\s*Main Phases\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Phases\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Steps\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Main Components\s*\n+(.*?)(?=\n##|\Z)',
        ]
        
        phase_text = None
        for pattern in phase_patterns:
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                phase_text = match.group(1)
                break
        
        # If no specific section, look in the whole content
        if not phase_text:
            phase_text = content
        
        # Extract numbered items (1., 2., etc.)
        numbered_pattern = r'^\d+\.\s*\*?\*?(.*?)(?:\n|$)'
        numbered_matches = re.findall(numbered_pattern, phase_text, re.MULTILINE)
        if numbered_matches:
            context.main_phases = [m.strip().rstrip('*') for m in numbered_matches][:10]
        
        # If no numbered items, look for bullet points with key phrases
        if not context.main_phases:
            bullet_pattern = r'^[-*]\s+\*?\*?(.*?)(?:\n|$)'
            bullet_matches = re.findall(bullet_pattern, phase_text, re.MULTILINE)
            if bullet_matches:
                # Filter for substantial items
                phases = [m.strip().rstrip('*') for m in bullet_matches if len(m.strip()) > 10]
                context.main_phases = phases[:10]
    
    def _extract_data_flow(self, content: str, context: MarkdownContext):
        """Extract data flow description from content."""
        patterns = [
            r'##\s*Data Flow\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Flow\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Pipeline\s*\n+(.*?)(?=\n##|\Z)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                flow_text = match.group(1).strip()
                # Look for flow indicators (→, ->, >>)
                flow_lines = [line.strip() for line in flow_text.split('\n') 
                             if any(indicator in line for indicator in ['→', '->', '>>', '|'])]
                if flow_lines:
                    context.data_flow = flow_lines[0]
                    break
    
    def _extract_components(self, content: str, context: MarkdownContext):
        """Extract key components from content."""
        # Look for component sections
        patterns = [
            r'##\s*(?:Key )?Components\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Main Components\s*\n+(.*?)(?=\n##|\Z)',
            r'##\s*Modules\s*\n+(.*?)(?=\n##|\Z)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                comp_text = match.group(1)
                
                # Extract from headers (### Component Name)
                header_pattern = r'###\s+(.*?)(?:\n|$)'
                headers = re.findall(header_pattern, comp_text)
                if headers:
                    context.key_components = [h.strip() for h in headers][:10]
                    break
                
                # Extract from bullet points
                bullet_pattern = r'^[-*]\s+\*?\*?(.*?)(?:\n|$)'
                bullets = re.findall(bullet_pattern, comp_text, re.MULTILINE)
                if bullets:
                    # Get first word/phrase from each bullet (component name)
                    components = []
                    for bullet in bullets:
                        # Extract text before colon or dash
                        comp_name = bullet.split(':')[0].split('-')[0].strip().rstrip('*')
                        if comp_name and len(comp_name) < 50:
                            components.append(comp_name)
                    context.key_components = components[:10]
                    break

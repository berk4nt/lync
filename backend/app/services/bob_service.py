"""
IBM Bob Service - Code Intelligence Layer
Provides both mock and real API implementations
"""
import re
import logging
from typing import List, Dict, Any
import httpx

from app.config import settings
from app.models.pr_analysis import (
    BobAnalysisResult,
    ChangedFile,
    DependencyImpact,
    RiskIndicators
)

logger = logging.getLogger(__name__)


class BobService:
    """
    IBM Bob service for code analysis
    Supports both mock and real API modes
    """
    
    def __init__(self, use_mock: bool | None = None):
        """
        Initialize Bob service
        
        Args:
            use_mock: Whether to use mock implementation. If None, uses settings.USE_MOCK_SERVICES
        """
        self.use_mock = use_mock if use_mock is not None else settings.USE_MOCK_SERVICES
        self.api_key = settings.IBM_BOB_API_KEY
        self.api_url = settings.IBM_BOB_API_URL
        
        logger.info(f"BobService initialized (mock_mode={self.use_mock})")
    
    async def analyze_pr(
        self,
        diff: str,
        pr_number: int,
        repository: str
    ) -> BobAnalysisResult:
        """
        Analyze pull request changes
        
        Args:
            diff: Git diff content
            pr_number: Pull request number
            repository: Repository name (e.g., "org/repo")
            
        Returns:
            BobAnalysisResult with code analysis
        """
        if self.use_mock:
            return await self._mock_analysis(diff, pr_number, repository)
        else:
            return await self._real_bob_api(diff, pr_number, repository)
    
    async def _mock_analysis(
        self,
        diff: str,
        pr_number: int,
        repository: str
    ) -> BobAnalysisResult:
        """
        Mock implementation of Bob analysis
        Simulates code analysis based on diff patterns
        """
        logger.info(f"Mock analyzing PR #{pr_number} from {repository}")
        
        # Parse diff to extract changed files
        changed_files = self._parse_diff(diff)
        
        # Detect patterns
        critical_path = self._detect_critical_path(changed_files)
        missing_tests = self._check_test_coverage(changed_files)
        config_changed = self._detect_config_changes(changed_files)
        env_vars = self._extract_env_vars(diff)
        
        # Calculate dependency impact
        dependency_impact = self._calculate_dependencies(changed_files)
        
        # Extract affected services
        affected_services = self._extract_services(changed_files)
        
        result = BobAnalysisResult(
            pr_id=f"PR-{pr_number}",
            repository=repository,
            changed_files=changed_files,
            affected_services=affected_services,
            dependency_impact=dependency_impact,
            risk_indicators=RiskIndicators(
                critical_path_touched=critical_path,
                missing_tests=missing_tests,
                config_changed=config_changed,
                env_variable_changed=env_vars
            )
        )
        
        logger.info(f"Mock analysis complete for PR #{pr_number}: "
                   f"critical_path={critical_path}, missing_tests={missing_tests}")
        
        return result
    
    async def _real_bob_api(
        self,
        diff: str,
        pr_number: int,
        repository: str
    ) -> BobAnalysisResult:
        """
        Real IBM Bob API implementation
        """
        logger.info(f"Calling real IBM Bob API for PR #{pr_number}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.api_url}/analyze",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "diff": diff,
                        "pr_number": pr_number,
                        "repository": repository
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                return BobAnalysisResult(**data)
                
            except httpx.HTTPError as e:
                logger.error(f"IBM Bob API error: {e}")
                # Fallback to mock on API error
                logger.warning("Falling back to mock analysis")
                return await self._mock_analysis(diff, pr_number, repository)
    
    def _parse_diff(self, diff: str) -> List[ChangedFile]:
        """
        Parse git diff to extract changed files
        
        Args:
            diff: Git diff content
            
        Returns:
            List of ChangedFile objects
        """
        files = []
        
        # Split diff by file
        file_diffs = re.split(r'\ndiff --git', diff)
        
        for file_diff in file_diffs:
            if not file_diff.strip():
                continue
            
            # Extract file path
            path_match = re.search(r'a/(.*?) b/', file_diff)
            if not path_match:
                continue
            
            file_path = path_match.group(1)
            
            # Count lines added/removed
            lines_added = len(re.findall(r'^\+[^+]', file_diff, re.MULTILINE))
            lines_removed = len(re.findall(r'^-[^-]', file_diff, re.MULTILINE))
            
            # Determine file type
            file_type = self._classify_file_type(file_path)
            
            # Check for corresponding test
            has_test = self._has_corresponding_test(file_path, file_diffs)
            
            # Extract modified functions (simplified)
            functions = self._extract_functions(file_diff)
            
            files.append(ChangedFile(
                path=file_path,
                type=file_type,
                lines_added=lines_added,
                lines_removed=lines_removed,
                has_corresponding_test=has_test,
                functions_modified=functions
            ))
        
        return files
    
    def _classify_file_type(self, file_path: str) -> str:
        """
        Classify file type based on path and name
        """
        path_lower = file_path.lower()
        
        # Test files
        if 'test' in path_lower or 'spec' in path_lower or path_lower.endswith('_test.py'):
            return "test"
        
        # Config files
        if any(x in path_lower for x in ['config', '.env', '.yml', '.yaml', '.json', '.toml']):
            return "config"
        
        # Documentation
        if any(x in path_lower for x in ['readme', 'doc', '.md']):
            return "documentation"
        
        # Core business logic (heuristic: services, models, controllers)
        if any(x in path_lower for x in ['service', 'model', 'controller', 'handler', 'processor']):
            return "core_business_logic"
        
        return "other"
    
    def _has_corresponding_test(self, file_path: str, all_diffs: List[str]) -> bool:
        """
        Check if there's a corresponding test file in the changes
        """
        # Simple heuristic: look for test file with similar name
        base_name = file_path.split('/')[-1].replace('.py', '').replace('.js', '')
        
        for diff in all_diffs:
            if f"test_{base_name}" in diff.lower() or f"{base_name}_test" in diff.lower():
                return True
        
        return False
    
    def _extract_functions(self, file_diff: str) -> List[str]:
        """
        Extract modified function names from diff
        """
        functions = []
        
        # Python functions
        py_functions = re.findall(r'^\+.*def\s+(\w+)\s*\(', file_diff, re.MULTILINE)
        functions.extend(py_functions)
        
        # JavaScript functions
        js_functions = re.findall(r'^\+.*function\s+(\w+)\s*\(', file_diff, re.MULTILINE)
        functions.extend(js_functions)
        
        # Arrow functions
        arrow_functions = re.findall(r'^\+.*const\s+(\w+)\s*=\s*\(', file_diff, re.MULTILINE)
        functions.extend(arrow_functions)
        
        return list(set(functions))[:10]  # Limit to 10 functions
    
    def _detect_critical_path(self, files: List[ChangedFile]) -> bool:
        """
        Detect if critical business logic is touched
        """
        critical_keywords = ['payment', 'auth', 'security', 'transaction', 'order', 'billing']
        
        for file in files:
            if file.type == "core_business_logic":
                path_lower = file.path.lower()
                if any(keyword in path_lower for keyword in critical_keywords):
                    return True
        
        return False
    
    def _check_test_coverage(self, files: List[ChangedFile]) -> bool:
        """
        Check if there are code changes without corresponding tests
        """
        has_code_changes = any(
            f.type in ["core_business_logic", "other"] and f.lines_added > 0
            for f in files
        )
        
        has_test_changes = any(f.type == "test" for f in files)
        
        # Missing tests if there are code changes but no test changes
        return has_code_changes and not has_test_changes
    
    def _detect_config_changes(self, files: List[ChangedFile]) -> bool:
        """
        Detect configuration file changes
        """
        return any(f.type == "config" for f in files)
    
    def _extract_env_vars(self, diff: str) -> List[str]:
        """
        Extract changed environment variables from diff
        """
        env_vars = []
        
        # Look for environment variable patterns
        patterns = [
            r'process\.env\.(\w+)',  # JavaScript
            r'os\.environ\[[\'"]([\w_]+)[\'"]\]',  # Python
            r'ENV\[[\'"]([\w_]+)[\'"]\]',  # Ruby
            r'\$\{(\w+)\}',  # Shell/Docker
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, diff)
            env_vars.extend(matches)
        
        return list(set(env_vars))[:10]  # Limit to 10 variables
    
    def _calculate_dependencies(self, files: List[ChangedFile]) -> DependencyImpact:
        """
        Calculate dependency impact (simplified heuristic)
        """
        # Simple heuristic based on file types and count
        core_files = [f for f in files if f.type == "core_business_logic"]
        
        # Direct impact: number of core files changed
        direct = len(core_files)
        
        # Transitive impact: estimate based on lines changed
        total_lines = sum(f.lines_added + f.lines_removed for f in core_files)
        transitive = min(total_lines // 10, 50)  # Cap at 50
        
        return DependencyImpact(
            direct=direct,
            transitive=transitive
        )
    
    def _extract_services(self, files: List[ChangedFile]) -> List[str]:
        """
        Extract affected service names from file paths
        """
        services = set()
        
        for file in files:
            # Extract service name from path (e.g., "services/payment/..." -> "payment")
            parts = file.path.split('/')
            
            for i, part in enumerate(parts):
                if part in ['services', 'service', 'src']:
                    if i + 1 < len(parts):
                        services.add(parts[i + 1])
        
        return list(services)[:10]  # Limit to 10 services

# Made with Bob

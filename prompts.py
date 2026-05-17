"""
Prompt engineering templates for IBM Watsonx.ai code analysis
"""

CODE_QUALITY_PROMPT = """You are an expert code reviewer analyzing {language} code.

Current heuristic metrics:
- Complexity: {complexity}/100
- Maintainability: {maintainability}/100
- Lines of Code: {lines}

Code to analyze:
```{language}
{code}
```

Provide a detailed analysis in JSON format:
{{
  "semantic_issues": ["issue1", "issue2"],
  "design_patterns": {{"violations": [], "recommendations": []}},
  "cognitive_complexity": {{"score": 0-100, "reasoning": ""}},
  "adjusted_scores": {{
    "complexity": 0-100,
    "maintainability": 0-100,
    "reasoning": ""
  }},
  "priority_fixes": ["fix1", "fix2"]
}}

Respond ONLY with valid JSON, no additional text."""

SECURITY_AUDIT_PROMPT = """You are a security expert auditing {language} code.

Code to audit:
```{language}
{code}
```

Identify security vulnerabilities in JSON format:
{{
  "vulnerabilities": [
    {{
      "type": "SQL Injection|XSS|CSRF|Authentication|Authorization|Data Exposure|etc",
      "severity": "Critical|High|Medium|Low",
      "line_range": "10-15",
      "description": "Detailed description of the vulnerability",
      "remediation": "How to fix this issue",
      "cwe_id": "CWE-XXX"
    }}
  ],
  "security_score": 0-100,
  "overall_risk": "Critical|High|Medium|Low"
}}

Respond ONLY with valid JSON, no additional text."""

REFACTORING_PROMPT = """Create a refactoring plan for this {language} code.

Current issues:
{issues}

Code:
```{language}
{code}
```

Provide step-by-step plan in JSON:
{{
  "refactoring_steps": [
    {{
      "priority": 1,
      "title": "Step title",
      "description": "Detailed description",
      "estimated_effort": "2 hours",
      "impact": "High|Medium|Low",
      "code_changes": "Specific code changes to make"
    }}
  ],
  "testing_strategy": "How to test these changes",
  "rollback_plan": "How to rollback if needed"
}}

Respond ONLY with valid JSON, no additional text."""

MODERNIZATION_PROMPT = """Modernize this legacy {language} code to current best practices.

Legacy code:
```{language}
{code}
```

Provide modernized version in JSON:
{{
  "modernized_code": "Complete modernized code here",
  "changes": [
    {{"from": "old pattern", "to": "new pattern", "reason": "why this is better"}}
  ],
  "performance_impact": "Expected performance improvements or considerations",
  "documentation": "Complete JSDoc/docstring for the modernized code"
}}

Respond ONLY with valid JSON, no additional text."""

HOTSPOT_ANALYSIS_PROMPT = """Analyze this {language} code file identified as a refactoring hotspot.

File: {filename}
Metrics:
- Complexity: {complexity}/100
- Maintainability: {maintainability}/100
- Security Risk: {security_risk}/100
- Lines: {lines}

Code:
```{language}
{code}
```

Provide comprehensive analysis in JSON:
{{
  "root_causes": ["Primary reason for high complexity", "Secondary reason"],
  "architectural_issues": ["Design pattern violations", "Coupling issues"],
  "quick_wins": ["Easy improvements that provide immediate value"],
  "long_term_strategy": "Overall refactoring approach",
  "estimated_effort": "Total hours to refactor",
  "business_impact": "How this affects the application"
}}

Respond ONLY with valid JSON, no additional text."""

def get_code_quality_prompt(code: str, language: str, complexity: int, 
                            maintainability: int, lines: int) -> str:
    """Generate code quality analysis prompt"""
    return CODE_QUALITY_PROMPT.format(
        language=language,
        code=code,
        complexity=complexity,
        maintainability=maintainability,
        lines=lines
    )

def get_security_audit_prompt(code: str, language: str) -> str:
    """Generate security audit prompt"""
    return SECURITY_AUDIT_PROMPT.format(
        language=language,
        code=code
    )

def get_refactoring_prompt(code: str, language: str, issues: str) -> str:
    """Generate refactoring plan prompt"""
    return REFACTORING_PROMPT.format(
        language=language,
        code=code,
        issues=issues
    )

def get_modernization_prompt(code: str, language: str) -> str:
    """Generate code modernization prompt"""
    return MODERNIZATION_PROMPT.format(
        language=language,
        code=code
    )

def get_hotspot_analysis_prompt(code: str, language: str, filename: str,
                                complexity: int, maintainability: int,
                                security_risk: int, lines: int) -> str:
    """Generate hotspot analysis prompt"""
    return HOTSPOT_ANALYSIS_PROMPT.format(
        language=language,
        filename=filename,
        code=code,
        complexity=complexity,
        maintainability=maintainability,
        security_risk=security_risk,
        lines=lines
    )

# Made with Bob

# IBM Watsonx.ai Integration Plan for CodeClimate

## Executive Summary

Transform CodeClimate from heuristic-based static analysis to **LLM-powered deep code audits** using IBM Watsonx.ai's `granite-34b-code-instruct` model. This integration will provide real-time, context-aware code analysis with intelligent reasoning capabilities.

---

## Current Architecture Analysis

### Existing Heuristic Logic (Lines 47-128)

**Strengths:**
- Fast, deterministic analysis
- No API costs
- Works offline
- Good baseline metrics

**Current Heuristics:**
1. **Complexity Score** (Line 104): `(control_flow_count * 5) + (lines / 20)`
   - Simple keyword matching for control flow
   - No understanding of nested complexity or cognitive load

2. **Maintainability Score** (Lines 107-110): `50 + comment_ratio - (complexity * 0.3)`
   - Basic comment ratio calculation
   - Penalizes "God Files" (>300 lines)
   - Doesn't assess code quality, naming conventions, or design patterns

3. **Security Risk** (Lines 94-95, 113): Keyword matching for `['apikey', 'secret', 'password', 'eval(', 'innerhtml']`
   - Limited to hardcoded patterns
   - Misses context-dependent vulnerabilities
   - No understanding of injection attacks, race conditions, or logic flaws

**Limitations:**
- No semantic understanding of code
- Cannot detect architectural anti-patterns
- Misses context-dependent issues
- No actionable refactoring suggestions

---

## Proposed Watsonx.ai Integration Architecture

### 1. Hybrid Analysis Model

```
┌─────────────────────────────────────────────────────────────┐
│                    CodeClimate Analysis Flow                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  File Scan → Heuristic Baseline → LLM Deep Analysis         │
│     ↓              ↓                      ↓                  │
│  Fast Stats    Quick Metrics      Intelligent Insights      │
│  (Free)        (Free)              (API Cost)                │
│                                                               │
│  ┌──────────┐   ┌──────────┐     ┌──────────────────┐      │
│  │ Line     │   │ Keyword  │     │ Watsonx.ai       │      │
│  │ Counting │→  │ Pattern  │  →  │ Granite-34B      │      │
│  │          │   │ Matching │     │ Code Analysis    │      │
│  └──────────┘   └──────────┘     └──────────────────┘      │
│                                            ↓                 │
│                                   ┌────────────────────┐    │
│                                   │ Enhanced Metrics:  │    │
│                                   │ • Semantic Issues  │    │
│                                   │ • Refactor Plans   │    │
│                                   │ • Security Context │    │
│                                   └────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### 2. Integration Points

#### A. **WatsonxCodeAnalyzer Class** (New)
```python
class WatsonxCodeAnalyzer:
    """
    Handles LLM-powered code analysis using IBM Watsonx.ai
    """
    def __init__(self, api_key, project_id, url="https://us-south.ml.cloud.ibm.com"):
        self.client = WatsonxLLM(
            model_id="ibm/granite-34b-code-instruct",
            url=url,
            apikey=api_key,
            project_id=project_id
        )
    
    def analyze_code_quality(self, code, language, heuristic_scores):
        """Deep semantic analysis with LLM reasoning"""
        
    def detect_security_vulnerabilities(self, code, language):
        """Context-aware security analysis"""
        
    def generate_refactoring_plan(self, code, language, issues):
        """Actionable refactoring suggestions"""
        
    def modernize_code(self, legacy_code, language):
        """Real code modernization (replaces simulate_llm_rewrite)"""
```

#### B. **Enhanced IBMBobConnector** (Modified)
- Keep existing heuristic methods as baseline
- Add `enable_llm_analysis` flag
- Implement fallback logic if API fails
- Add cost tracking per analysis

#### C. **New Analysis Pipeline**
```python
def enhanced_code_pulse(self, directory_path, use_llm=True):
    """
    1. Run fast heuristic scan (existing logic)
    2. Identify high-priority files (hotspots)
    3. Run LLM deep analysis on critical files only
    4. Merge heuristic + LLM insights
    5. Return enriched results
    """
```

---

## Detailed Implementation Plan

### Phase 1: Core Watsonx.ai Integration

#### Task 1.1: Credential Management
**File:** `config.py` (new)
```python
import os
from dataclasses import dataclass

@dataclass
class WatsonxConfig:
    api_key: str = os.getenv("WATSONX_API_KEY", "")
    project_id: str = os.getenv("WATSONX_PROJECT_ID", "")
    url: str = "https://us-south.ml.cloud.ibm.com"
    model_id: str = "ibm/granite-34b-code-instruct"
    max_tokens: int = 2048
    temperature: float = 0.1  # Low for deterministic code analysis
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.project_id)
```

**Environment Variables:**
```bash
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
```

#### Task 1.2: WatsonxCodeAnalyzer Implementation
**File:** `watsonx_analyzer.py` (new)

**Key Methods:**

1. **`analyze_code_quality()`**
   - Input: Code snippet, language, heuristic baseline scores
   - Prompt: "Analyze this {language} code for quality issues. Current metrics: Complexity={X}, Maintainability={Y}. Provide: 1) Semantic issues, 2) Design pattern violations, 3) Cognitive complexity assessment, 4) Adjusted scores with reasoning."
   - Output: Enhanced scores + detailed reasoning

2. **`detect_security_vulnerabilities()`**
   - Input: Code snippet, language
   - Prompt: "Perform security audit on this {language} code. Identify: 1) Injection vulnerabilities, 2) Authentication/authorization flaws, 3) Data exposure risks, 4) Race conditions, 5) Cryptographic issues. Rate severity (Critical/High/Medium/Low)."
   - Output: List of vulnerabilities with severity + remediation steps

3. **`generate_refactoring_plan()`**
   - Input: Code snippet, identified issues
   - Prompt: "Create step-by-step refactoring plan for this code. Issues: {issues}. Provide: 1) Priority order, 2) Specific changes, 3) Expected impact, 4) Testing strategy."
   - Output: Structured refactoring roadmap

4. **`modernize_code()`** (Replaces `simulate_llm_rewrite`)
   - Input: Legacy code, target language/version
   - Prompt: "Modernize this code using current best practices. Provide: 1) Refactored code, 2) Explanation of changes, 3) Performance implications, 4) JSDoc/docstring."
   - Output: Modern code + documentation + summary

#### Task 1.3: Prompt Engineering Templates
**File:** `prompts.py` (new)

```python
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
"""

SECURITY_AUDIT_PROMPT = """You are a security expert auditing {language} code.

Code to audit:
```{language}
{code}
```

Identify security vulnerabilities in JSON format:
{{
  "vulnerabilities": [
    {{
      "type": "SQL Injection|XSS|CSRF|etc",
      "severity": "Critical|High|Medium|Low",
      "line_range": "10-15",
      "description": "",
      "remediation": "",
      "cwe_id": "CWE-XXX"
    }}
  ],
  "security_score": 0-100,
  "overall_risk": "Critical|High|Medium|Low"
}}
"""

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
      "title": "",
      "description": "",
      "estimated_effort": "hours",
      "impact": "High|Medium|Low",
      "code_changes": ""
    }}
  ],
  "testing_strategy": "",
  "rollback_plan": ""
}}
"""

MODERNIZATION_PROMPT = """Modernize this legacy {language} code to current best practices.

Legacy code:
```{language}
{code}
```

Provide:
1. Modernized code using latest language features
2. Explanation of each change
3. Performance implications
4. Complete documentation

Format as JSON:
{{
  "modernized_code": "",
  "changes": [
    {{"from": "", "to": "", "reason": ""}}
  ],
  "performance_impact": "",
  "documentation": ""
}}
"""
```

---

### Phase 2: Enhanced Analysis Features

#### Task 2.1: Smart File Prioritization
**Logic:** Only run expensive LLM analysis on files that need it

```python
def prioritize_files_for_llm(self, analyzed_files):
    """
    Prioritize files for LLM analysis based on:
    1. Hotspots (Complexity > 70, Maintainability < 40)
    2. Security flags > 0
    3. Files > 200 lines
    4. Recent changes (if git available)
    
    Returns: Top 10 files for deep analysis
    """
    priority_files = []
    for f in analyzed_files:
        score = 0
        if f['Complexity'] > 70: score += 3
        if f['Maintainability'] < 40: score += 3
        if f['Security Risk'] > 50: score += 4
        if f['Lines'] > 200: score += 1
        
        if score >= 4:
            priority_files.append((f, score))
    
    priority_files.sort(key=lambda x: x[1], reverse=True)
    return [f[0] for f in priority_files[:10]]
```

#### Task 2.2: Streaming Analysis UI
**Update:** `render_code_pulse()` to show real-time LLM analysis

```python
if use_llm and watsonx_config.is_configured():
    st.info("🤖 Running LLM deep analysis on critical files...")
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    priority_files = prioritize_files_for_llm(analyzed_files)
    
    for i, file_data in enumerate(priority_files):
        status_text.text(f"Analyzing {file_data['File']}...")
        llm_insights = watsonx_analyzer.analyze_code_quality(...)
        # Merge insights
        progress_bar.progress((i + 1) / len(priority_files))
    
    status_text.text("✅ LLM analysis complete!")
```

#### Task 2.3: Cost Tracking
**Add to session state:**
```python
if 'api_costs' not in st.session_state:
    st.session_state.api_costs = {
        'total_tokens': 0,
        'estimated_cost': 0.0,
        'api_calls': 0
    }
```

**Display in sidebar:**
```python
st.metric("API Calls", st.session_state.api_costs['api_calls'])
st.metric("Tokens Used", f"{st.session_state.api_costs['total_tokens']:,}")
st.metric("Est. Cost", f"${st.session_state.api_costs['estimated_cost']:.4f}")
```

---

### Phase 3: UI Enhancements

#### Task 3.1: LLM Insights Panel
**New component in Code Pulse tab:**

```python
def render_llm_insights():
    st.subheader("🤖 LLM-Powered Insights")
    
    for file_data in priority_analyzed_files:
        with st.expander(f"📄 {file_data['File']} - LLM Analysis"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Heuristic Scores**")
                st.metric("Complexity", file_data['Complexity'])
                st.metric("Maintainability", file_data['Maintainability'])
            
            with col2:
                st.markdown("**LLM-Adjusted Scores**")
                st.metric("Complexity", file_data['llm_complexity'], 
                         delta=file_data['llm_complexity'] - file_data['Complexity'])
                st.metric("Maintainability", file_data['llm_maintainability'],
                         delta=file_data['llm_maintainability'] - file_data['Maintainability'])
            
            st.markdown("**Semantic Issues Found:**")
            for issue in file_data['llm_insights']['semantic_issues']:
                st.warning(f"⚠️ {issue}")
            
            st.markdown("**Recommended Fixes:**")
            for fix in file_data['llm_insights']['priority_fixes']:
                st.info(f"💡 {fix}")
```

#### Task 3.2: Enhanced Refactoring Tab
**Replace disabled buttons with real LLM-generated plans:**

```python
def render_refactoring():
    # ... existing code ...
    
    for i, h in enumerate(hotspots):
        with st.expander(f"**#{i+1}: {h['File']}**"):
            # ... existing metrics ...
            
            if st.button(f"🤖 Generate AI Refactoring Plan", key=f"fix_btn_{i}"):
                with st.spinner("Watsonx.ai is analyzing..."):
                    code = read_file_content(h['File'])
                    plan = watsonx_analyzer.generate_refactoring_plan(
                        code, h['Language'], h['issues']
                    )
                
                st.markdown("### 📋 Refactoring Plan")
                for step in plan['refactoring_steps']:
                    st.markdown(f"**Step {step['priority']}: {step['title']}**")
                    st.write(step['description'])
                    st.code(step['code_changes'], language=h['Language'].lower())
                    st.caption(f"Effort: {step['estimated_effort']} | Impact: {step['impact']}")
```

#### Task 3.3: Real Legacy-to-Logic Translator
**Replace `simulate_llm_rewrite()` with actual Watsonx.ai call:**

```python
def render_translator():
    # ... existing UI ...
    
    if translate_btn:
        with st.spinner("🤖 Watsonx.ai is modernizing your code..."):
            result = watsonx_analyzer.modernize_code(
                legacy_code, 
                language=detect_language(legacy_code)
            )
        
        st.markdown("### 📝 Change Summary")
        for change in result['changes']:
            st.info(f"**{change['from']}** → **{change['to']}**\n\n{change['reason']}")
        
        st.markdown("### ✨ Modernized Code")
        st.code(result['modernized_code'], language="javascript")
        
        st.markdown("### 📖 Documentation")
        st.code(result['documentation'], language="javascript")
        
        st.markdown("### ⚡ Performance Impact")
        st.success(result['performance_impact'])
```

---

### Phase 4: Error Handling & Optimization

#### Task 4.1: Graceful Fallback
```python
def analyze_with_fallback(self, code, language, heuristic_scores):
    """Try LLM analysis, fall back to heuristics if it fails"""
    try:
        if self.watsonx_config.is_configured():
            return self.watsonx_analyzer.analyze_code_quality(
                code, language, heuristic_scores
            )
    except Exception as e:
        st.warning(f"LLM analysis unavailable: {str(e)}. Using heuristic baseline.")
        return heuristic_scores
```

#### Task 4.2: Batch Processing
```python
def batch_analyze_files(self, files, batch_size=5):
    """Process files in batches to avoid rate limits"""
    results = []
    for i in range(0, len(files), batch_size):
        batch = files[i:i+batch_size]
        batch_results = self._analyze_batch(batch)
        results.extend(batch_results)
        time.sleep(1)  # Rate limiting
    return results
```

#### Task 4.3: Caching
```python
@st.cache_data(ttl=3600)
def cached_llm_analysis(file_path, file_hash):
    """Cache LLM results for 1 hour to avoid redundant API calls"""
    return watsonx_analyzer.analyze_code_quality(...)
```

---

## Implementation Checklist

### Files to Create:
- [ ] `config.py` - Watsonx.ai configuration management
- [ ] `watsonx_analyzer.py` - Core LLM integration class
- [ ] `prompts.py` - Prompt engineering templates
- [ ] `.env.example` - Template for environment variables

### Files to Modify:
- [ ] `app.py` - Integrate WatsonxCodeAnalyzer
  - [ ] Update `IBMBobConnector.__init__()` to accept Watsonx config
  - [ ] Replace `simulate_llm_rewrite()` with real implementation
  - [ ] Add LLM analysis to `get_code_pulse()`
  - [ ] Update UI components for LLM insights
  - [ ] Add cost tracking display

### Testing Strategy:
1. **Unit Tests:** Test WatsonxCodeAnalyzer methods with mock responses
2. **Integration Tests:** Test with small code samples
3. **Demo Mode:** Verify LLM works with CareBridge demo data
4. **Real Directory:** Test on actual codebase
5. **Error Scenarios:** Test API failures, rate limits, invalid credentials

---

## Cost Optimization Strategies

### 1. Smart Prioritization
- Only analyze top 10 critical files with LLM
- Use heuristics for initial filtering
- Cache results for unchanged files

### 2. Token Management
- Limit code snippets to 500 lines max
- Use code summarization for large files
- Batch similar files together

### 3. Model Selection
- `granite-34b-code-instruct`: Best for code analysis
- Consider `granite-20b-code-instruct` for cost savings
- Use streaming for long responses

### 4. Estimated Costs (Granite-34B)
- Input: ~$0.0005 per 1K tokens
- Output: ~$0.0015 per 1K tokens
- Average analysis: ~2K tokens = $0.003 per file
- 100 files (10 deep analyzed): ~$0.03 per audit

---

## Success Metrics

### Before (Heuristic Only):
- ❌ No semantic understanding
- ❌ False positives on security
- ❌ Generic refactoring advice
- ❌ Simulated code modernization

### After (LLM-Powered):
- ✅ Context-aware code analysis
- ✅ Accurate vulnerability detection
- ✅ Actionable refactoring plans
- ✅ Real code modernization
- ✅ Intelligent complexity assessment
- ✅ Design pattern recommendations

---

## Next Steps

1. **Review this plan** - Confirm approach and priorities
2. **Set up credentials** - Ensure IBM Cloud API key and project ID are ready
3. **Switch to Code mode** - Begin implementation
4. **Iterative testing** - Test each component as it's built
5. **Demo preparation** - Ensure CareBridge demo showcases LLM capabilities

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      CodeClimate v4.0                            │
│                   (LLM-Powered Edition)                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         Streamlit UI Layer              │
        │  • Code Pulse Dashboard                 │
        │  • Legacy-to-Logic Translator           │
        │  • Refactoring Roadmap                  │
        │  • Onboarding Simulator                 │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      IBMBobConnector (Enhanced)         │
        │  • Heuristic Analysis (Fast Baseline)   │
        │  • File Prioritization                  │
        │  • LLM Integration Orchestration        │
        └─────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
    ┌───────────────────┐       ┌──────────────────────┐
    │ Heuristic Engine  │       │ WatsonxCodeAnalyzer  │
    │ (Free, Fast)      │       │ (IBM Watsonx.ai)     │
    ├───────────────────┤       ├──────────────────────┤
    │ • Line counting   │       │ • Semantic analysis  │
    │ • Keyword match   │       │ • Security audit     │
    │ • Basic metrics   │       │ • Refactor plans     │
    └───────────────────┘       │ • Code modernization │
                                └──────────────────────┘
                                          │
                                          ▼
                            ┌──────────────────────────┐
                            │  IBM Watsonx.ai API      │
                            │  granite-34b-code-instruct│
                            └──────────────────────────┘
```

---

**Ready to transform CodeClimate into an intelligent code auditing platform!** 🚀
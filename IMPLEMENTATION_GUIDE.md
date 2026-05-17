# Quick Start Implementation Guide

## Overview

This guide provides step-by-step instructions to integrate IBM Watsonx.ai into your CodeClimate application, transforming it from heuristic-based analysis to LLM-powered deep code audits.

---

## Prerequisites

✅ IBM Cloud account with Watsonx.ai access  
✅ API Key and Project ID from IBM Cloud  
✅ Python 3.8+ installed  
✅ Existing CodeClimate application running  

---

## Phase 1: Setup & Configuration (15 minutes)

### Step 1: Create Environment Configuration

Create `.env` file in project root:

```bash
# .env
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

Create `.env.example` template:

```bash
# .env.example
WATSONX_API_KEY=your_api_key_here
WATSONX_PROJECT_ID=your_project_id_here
WATSONX_URL=https://us-south.ml.cloud.ibm.com
```

### Step 2: Update requirements.txt

Ensure these packages are included:

```txt
streamlit>=1.32.0
pandas>=2.0.0
plotly>=5.18.0
ibm-watsonx-ai>=0.2.6
requests>=2.31.0
python-dotenv>=1.0.0  # ADD THIS
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Step 3: Create config.py

```python
# config.py
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class WatsonxConfig:
    """Configuration for IBM Watsonx.ai integration"""
    api_key: str = os.getenv("WATSONX_API_KEY", "")
    project_id: str = os.getenv("WATSONX_PROJECT_ID", "")
    url: str = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
    model_id: str = "ibm/granite-34b-code-instruct"
    max_tokens: int = 2048
    temperature: float = 0.1
    top_p: float = 0.95
    top_k: int = 50
    
    def is_configured(self) -> bool:
        """Check if credentials are properly configured"""
        return bool(self.api_key and self.project_id)
    
    def get_model_params(self) -> dict:
        """Get model parameters for API calls"""
        return {
            "max_new_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "top_k": self.top_k
        }
```

---

## Phase 2: Core LLM Integration (30 minutes)

### Step 4: Create prompts.py

```python
# prompts.py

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

Respond ONLY with valid JSON, no additional text."""

MODERNIZATION_PROMPT = """Modernize this legacy {language} code to current best practices.

Legacy code:
```{language}
{code}
```

Provide modernized version in JSON:
{{
  "modernized_code": "",
  "changes": [
    {{"from": "", "to": "", "reason": ""}}
  ],
  "performance_impact": "",
  "documentation": ""
}}

Respond ONLY with valid JSON, no additional text."""
```

### Step 5: Create watsonx_analyzer.py

```python
# watsonx_analyzer.py
import json
from ibm_watsonx_ai.foundation_models import Model
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
from config import WatsonxConfig
from prompts import (
    CODE_QUALITY_PROMPT,
    SECURITY_AUDIT_PROMPT,
    REFACTORING_PROMPT,
    MODERNIZATION_PROMPT
)

class WatsonxCodeAnalyzer:
    """Handles LLM-powered code analysis using IBM Watsonx.ai"""
    
    def __init__(self, config: WatsonxConfig):
        self.config = config
        self.model = Model(
            model_id=config.model_id,
            params=config.get_model_params(),
            credentials={
                "apikey": config.api_key,
                "url": config.url
            },
            project_id=config.project_id
        )
        self.total_tokens = 0
        self.api_calls = 0
    
    def _call_llm(self, prompt: str) -> dict:
        """Make API call to Watsonx.ai and parse JSON response"""
        try:
            self.api_calls += 1
            response = self.model.generate_text(prompt=prompt)
            
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
            else:
                raise ValueError("No valid JSON found in response")
                
        except Exception as e:
            raise Exception(f"LLM API call failed: {str(e)}")
    
    def analyze_code_quality(self, code: str, language: str, heuristic_scores: dict) -> dict:
        """Deep semantic analysis with LLM reasoning"""
        prompt = CODE_QUALITY_PROMPT.format(
            language=language,
            code=code[:2000],  # Limit to 2000 chars
            complexity=heuristic_scores.get('Complexity', 0),
            maintainability=heuristic_scores.get('Maintainability', 0),
            lines=heuristic_scores.get('Lines', 0)
        )
        
        result = self._call_llm(prompt)
        return result
    
    def detect_security_vulnerabilities(self, code: str, language: str) -> dict:
        """Context-aware security analysis"""
        prompt = SECURITY_AUDIT_PROMPT.format(
            language=language,
            code=code[:2000]
        )
        
        result = self._call_llm(prompt)
        return result
    
    def generate_refactoring_plan(self, code: str, language: str, issues: str) -> dict:
        """Actionable refactoring suggestions"""
        prompt = REFACTORING_PROMPT.format(
            language=language,
            code=code[:2000],
            issues=issues
        )
        
        result = self._call_llm(prompt)
        return result
    
    def modernize_code(self, legacy_code: str, language: str) -> dict:
        """Real code modernization"""
        prompt = MODERNIZATION_PROMPT.format(
            language=language,
            code=legacy_code[:2000]
        )
        
        result = self._call_llm(prompt)
        return result
    
    def get_usage_stats(self) -> dict:
        """Return API usage statistics"""
        return {
            "api_calls": self.api_calls,
            "total_tokens": self.total_tokens,
            "estimated_cost": self.total_tokens * 0.001  # Rough estimate
        }
```

---

## Phase 3: Integrate into app.py (45 minutes)

### Step 6: Update Imports in app.py

Add at the top of [`app.py`](app.py:1):

```python
import json
from config import WatsonxConfig
from watsonx_analyzer import WatsonxCodeAnalyzer
```

### Step 7: Modify IBMBobConnector.__init__

Update [`IBMBobConnector.__init__()`](app.py:43-45):

```python
def __init__(self, api_key=None):
    self.api_key = api_key
    self.watsonx_config = WatsonxConfig()
    self.watsonx_analyzer = None
    
    if self.watsonx_config.is_configured():
        try:
            self.watsonx_analyzer = WatsonxCodeAnalyzer(self.watsonx_config)
        except Exception as e:
            print(f"Failed to initialize Watsonx analyzer: {e}")
```

### Step 8: Add LLM Enhancement Method

Add new method to [`IBMBobConnector`](app.py:39) class:

```python
def _enhance_with_llm(self, file_data: dict, file_content: str) -> dict:
    """Enhance heuristic analysis with LLM insights"""
    if not self.watsonx_analyzer:
        return file_data
    
    try:
        # Get LLM analysis
        llm_result = self.watsonx_analyzer.analyze_code_quality(
            code=file_content,
            language=file_data['Language'],
            heuristic_scores=file_data
        )
        
        # Merge results
        file_data['llm_insights'] = llm_result
        file_data['llm_complexity'] = llm_result['adjusted_scores']['complexity']
        file_data['llm_maintainability'] = llm_result['adjusted_scores']['maintainability']
        
        # Get security analysis
        security_result = self.watsonx_analyzer.detect_security_vulnerabilities(
            code=file_content,
            language=file_data['Language']
        )
        file_data['llm_security'] = security_result
        
    except Exception as e:
        print(f"LLM enhancement failed for {file_data['File']}: {e}")
    
    return file_data

def _prioritize_for_llm(self, analyzed_files: list) -> list:
    """Select top files for LLM analysis"""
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

### Step 9: Update get_code_pulse Method

Modify [`get_code_pulse()`](app.py:47) to add LLM parameter:

```python
def get_code_pulse(self, directory_path, demo_mode=False, use_llm=True):
    """
    Deep-Scan Engine with optional LLM enhancement
    """
    if demo_mode:
        return self._get_demo_data(), 4500
    
    analyzed_files = []
    total_lines_scanned = 0
    
    # ... existing heuristic scan logic ...
    
    # NEW: LLM Enhancement
    if use_llm and self.watsonx_analyzer and analyzed_files:
        priority_files = self._prioritize_for_llm(analyzed_files)
        
        for file_data in priority_files:
            file_path = os.path.join(directory_path, file_data['File'])
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self._enhance_with_llm(file_data, content)
            except Exception as e:
                print(f"Could not enhance {file_data['File']}: {e}")
    
    return analyzed_files, total_lines_scanned
```

### Step 10: Replace simulate_llm_rewrite

Update [`simulate_llm_rewrite()`](app.py:147-162):

```python
def modernize_code_with_llm(self, code_text: str, language: str = "javascript"):
    """Real LLM-powered code modernization"""
    if self.watsonx_analyzer:
        try:
            result = self.watsonx_analyzer.modernize_code(code_text, language)
            return (
                result['modernized_code'],
                result['changes'],
                result['documentation']
            )
        except Exception as e:
            print(f"LLM modernization failed: {e}")
    
    # Fallback to simulation
    return self._simulate_modernization(code_text)

def _simulate_modernization(self, code_text):
    """Fallback simulation (existing logic)"""
    time.sleep(2)
    summary = "Refactored the imperative loop into a declarative `filter` and `map` chain..."
    code = """// Modern ES6+ / Python Equivalent
const extractActiveUsers = (data) => {
  return data
    .filter(item => item.active)
    .map(item => item.name);
};"""
    docs = """/**
 * Extracts names of all active users from the provided dataset.
 * @param {Array<Object>} data - Array of user objects.
 * @returns {Array<string>} - Array of active user names.
 */"""
    return code, summary, docs
```

### Step 11: Update Session State

Add to session state initialization (around [`line 167`](app.py:167)):

```python
if 'llm_enabled' not in st.session_state: 
    st.session_state.llm_enabled = True
if 'api_costs' not in st.session_state: 
    st.session_state.api_costs = {'tokens': 0, 'cost': 0.0, 'calls': 0}
```

### Step 12: Update Sidebar UI

Add LLM toggle in [`render_sidebar()`](app.py:215) after line 231:

```python
st.divider()
st.markdown("#### 🤖 LLM Analysis")

if bob_connector.watsonx_config.is_configured():
    llm_enabled = st.toggle(
        "Enable Watsonx.ai Deep Analysis", 
        value=st.session_state.llm_enabled,
        help="Use IBM Granite-34B for intelligent code analysis"
    )
    st.session_state.llm_enabled = llm_enabled
    
    if llm_enabled:
        st.success("✅ Watsonx.ai Connected")
else:
    st.error("⚠️ Watsonx.ai Not Configured")
    st.info("Set WATSONX_API_KEY and WATSONX_PROJECT_ID in .env file")
    st.session_state.llm_enabled = False
```

### Step 13: Update Run Audit Button

Modify the audit button logic (around [`line 235`](app.py:235)):

```python
if st.button("🚀 Run Full Audit", use_container_width=True, type="primary"):
    if directory_path:
        with st.spinner("IBM Bob is deep-scanning the workspace..."):
            try:
                files, lines = bob_connector.get_code_pulse(
                    directory_path, 
                    demo_mode=demo_mode,
                    use_llm=st.session_state.llm_enabled  # ADD THIS
                )
                st.session_state.analyzed_files = files
                st.session_state.total_lines = lines
                st.session_state.directory_path = directory_path
                st.session_state.audit_run = True
                
                # Update API costs
                if bob_connector.watsonx_analyzer:
                    stats = bob_connector.watsonx_analyzer.get_usage_stats()
                    st.session_state.api_costs = stats
                
                st.success("Audit Complete!")
            except Exception as e:
                st.error(f"Error during scan: {str(e)}")
```

### Step 14: Update Legacy Translator

Modify [`render_translator()`](app.py:315) around line 328:

```python
if translate_btn:
    with st.spinner("🤖 Watsonx.ai is modernizing your code..."):
        code, changes, docs = bob_connector.modernize_code_with_llm(
            legacy_code,
            language="javascript"
        )
    
    if isinstance(changes, str):
        # Old format (simulation)
        st.markdown("### 📝 Technical Logic Summary")
        st.info(changes)
    else:
        # New format (LLM)
        st.markdown("### 📝 Changes Made")
        for change in changes:
            st.info(f"**{change['from']}** → **{change['to']}**\n\n{change['reason']}")
    
    st.markdown("### ✨ Modernized Code")
    st.code(code, language="javascript")
    
    st.markdown("### 📖 Documentation Block")
    st.code(docs, language="javascript")
```

---

## Phase 4: Testing (20 minutes)

### Step 15: Test Configuration

```bash
# Verify environment variables
python -c "from config import WatsonxConfig; c = WatsonxConfig(); print(f'Configured: {c.is_configured()}')"
```

### Step 16: Test Watsonx Connection

```bash
# Test API connection
python -c "from watsonx_analyzer import WatsonxCodeAnalyzer; from config import WatsonxConfig; a = WatsonxCodeAnalyzer(WatsonxConfig()); print('Connection successful!')"
```

### Step 17: Run Application

```bash
streamlit run app.py
```

### Step 18: Test Features

1. ✅ Enable "Watsonx.ai Deep Analysis" toggle
2. ✅ Run audit on demo mode
3. ✅ Check for LLM insights in results
4. ✅ Test Legacy-to-Logic translator
5. ✅ Verify cost tracking in sidebar

---

## Troubleshooting

### Issue: "Watsonx.ai Not Configured"

**Solution:** Check `.env` file exists and contains valid credentials

```bash
cat .env
# Should show WATSONX_API_KEY and WATSONX_PROJECT_ID
```

### Issue: "LLM API call failed"

**Solution:** Verify API key and project ID are correct

```python
# Test credentials
from ibm_watsonx_ai.foundation_models import Model

model = Model(
    model_id="ibm/granite-34b-code-instruct",
    credentials={"apikey": "YOUR_KEY", "url": "https://us-south.ml.cloud.ibm.com"},
    project_id="YOUR_PROJECT_ID"
)
print(model.generate_text("Hello"))
```

### Issue: JSON parsing errors

**Solution:** Update prompts to be more explicit about JSON-only responses

### Issue: Slow performance

**Solution:** Reduce number of files analyzed or decrease max_tokens in config

---

## Next Steps

1. ✅ **Test thoroughly** with different codebases
2. ✅ **Monitor costs** using the API usage tracker
3. ✅ **Fine-tune prompts** based on results
4. ✅ **Add caching** for repeated analyses
5. ✅ **Implement batch processing** for large repos

---

## Success Checklist

- [ ] Environment variables configured
- [ ] Dependencies installed
- [ ] config.py created
- [ ] prompts.py created
- [ ] watsonx_analyzer.py created
- [ ] app.py updated with imports
- [ ] IBMBobConnector enhanced
- [ ] UI updated with LLM toggle
- [ ] Legacy translator using real LLM
- [ ] Application runs without errors
- [ ] LLM analysis produces results
- [ ] Cost tracking displays correctly

---

**Estimated Total Implementation Time: 2 hours**

**Ready to transform CodeClimate into an intelligent code auditing platform!** 🚀
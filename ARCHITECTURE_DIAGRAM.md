# CodeClimate Architecture: Heuristic vs LLM-Powered Analysis

## Current Architecture (Heuristic-Based)

```mermaid
graph TD
    A[User Uploads Directory] --> B[IBMBobConnector.get_code_pulse]
    B --> C[Walk Directory Tree]
    C --> D[Read File Content]
    D --> E[Count Lines & Comments]
    D --> F[Keyword Pattern Matching]
    F --> G[Control Flow: if/for/while]
    F --> H[Security: apikey/password/eval]
    E --> I[Calculate Complexity Score]
    G --> I
    I --> J[Calculate Maintainability]
    E --> J
    H --> K[Calculate Security Risk]
    I --> K
    J --> L[Return Heuristic Scores]
    K --> L
    L --> M[Display in Streamlit UI]
    
    style I fill:#ff6b6b
    style J fill:#ff6b6b
    style K fill:#ff6b6b
    style L fill:#ff6b6b
```

**Limitations:**
- ❌ No semantic understanding
- ❌ Simple keyword matching
- ❌ Cannot detect design patterns
- ❌ Misses context-dependent issues

---

## Proposed Architecture (LLM-Enhanced)

```mermaid
graph TD
    A[User Uploads Directory] --> B[IBMBobConnector.get_code_pulse]
    B --> C[Fast Heuristic Scan]
    C --> D[Generate Baseline Metrics]
    D --> E{LLM Enabled?}
    
    E -->|No| F[Return Heuristic Only]
    F --> G[Display in UI]
    
    E -->|Yes| H[Prioritize Files]
    H --> I[Top 10 Critical Files]
    I --> J[WatsonxCodeAnalyzer]
    
    J --> K[Semantic Analysis]
    J --> L[Security Audit]
    J --> M[Refactoring Plans]
    
    K --> N[Granite-34B Code Instruct]
    L --> N
    M --> N
    
    N --> O[LLM Insights]
    O --> P[Merge with Heuristics]
    D --> P
    
    P --> Q[Enhanced Metrics]
    Q --> G
    
    style C fill:#4ecdc4
    style D fill:#4ecdc4
    style J fill:#95e1d3
    style N fill:#f38181
    style O fill:#f38181
    style P fill:#aa96da
    style Q fill:#aa96da
```

**Enhancements:**
- ✅ Semantic code understanding
- ✅ Context-aware security analysis
- ✅ Actionable refactoring suggestions
- ✅ Real code modernization
- ✅ Design pattern detection

---

## Data Flow: Heuristic Baseline → LLM Enhancement

```mermaid
sequenceDiagram
    participant U as User
    participant UI as Streamlit UI
    participant IBC as IBMBobConnector
    participant H as Heuristic Engine
    participant P as File Prioritizer
    participant W as WatsonxCodeAnalyzer
    participant API as Watsonx.ai API
    
    U->>UI: Click "Run Full Audit"
    UI->>IBC: get_code_pulse(directory)
    
    rect rgb(200, 220, 240)
        Note over IBC,H: Phase 1: Fast Heuristic Scan
        IBC->>H: Scan all files
        H->>H: Count lines, keywords
        H->>H: Calculate baseline scores
        H-->>IBC: Return heuristic metrics
    end
    
    rect rgb(240, 200, 220)
        Note over IBC,P: Phase 2: Smart Prioritization
        IBC->>P: Identify critical files
        P->>P: Filter: Complexity>70, Maint<40
        P-->>IBC: Top 10 priority files
    end
    
    rect rgb(220, 240, 200)
        Note over IBC,API: Phase 3: LLM Deep Analysis
        loop For each priority file
            IBC->>W: analyze_code_quality(code, baseline)
            W->>API: Send prompt + code
            API->>API: Granite-34B reasoning
            API-->>W: LLM insights (JSON)
            W->>W: Parse & validate
            W-->>IBC: Enhanced metrics
        end
    end
    
    rect rgb(255, 240, 200)
        Note over IBC,UI: Phase 4: Merge & Display
        IBC->>IBC: Merge heuristic + LLM data
        IBC-->>UI: Complete analysis results
        UI->>U: Display enhanced dashboard
    end
```

---

## Component Architecture

```mermaid
graph LR
    subgraph "Frontend Layer"
        A[Streamlit UI]
        A1[Code Pulse Tab]
        A2[Legacy Translator]
        A3[Refactoring Tab]
        A4[Onboarding Tab]
    end
    
    subgraph "Business Logic Layer"
        B[IBMBobConnector]
        B1[get_code_pulse]
        B2[get_hotspots]
        B3[prioritize_files]
    end
    
    subgraph "Analysis Engines"
        C[Heuristic Engine]
        C1[Line Counter]
        C2[Keyword Matcher]
        C3[Score Calculator]
        
        D[WatsonxCodeAnalyzer]
        D1[analyze_code_quality]
        D2[detect_vulnerabilities]
        D3[generate_refactor_plan]
        D4[modernize_code]
    end
    
    subgraph "External Services"
        E[IBM Watsonx.ai API]
        E1[granite-34b-code-instruct]
    end
    
    subgraph "Configuration"
        F[config.py]
        F1[WatsonxConfig]
        F2[Environment Variables]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    F --> D
    
    style C fill:#ffeaa7
    style D fill:#74b9ff
    style E fill:#fd79a8
    style F fill:#a29bfe
```

---

## File Structure (After Implementation)

```
CodeClimate/
├── app.py                          # Main Streamlit application (MODIFIED)
├── config.py                       # Watsonx.ai configuration (NEW)
├── watsonx_analyzer.py             # LLM integration class (NEW)
├── prompts.py                      # Prompt engineering templates (NEW)
├── requirements.txt                # Dependencies (EXISTING)
├── .env.example                    # Environment template (NEW)
├── .gitignore                      # Git ignore rules (EXISTING)
├── WATSONX_INTEGRATION_PLAN.md     # This planning document (NEW)
└── ARCHITECTURE_DIAGRAM.md         # Architecture diagrams (NEW)
```

---

## Integration Points in app.py

### 1. Import Section (Lines 1-6)
```python
# ADD:
from config import WatsonxConfig
from watsonx_analyzer import WatsonxCodeAnalyzer
import json
```

### 2. IBMBobConnector.__init__ (Lines 43-45)
```python
# MODIFY:
def __init__(self, api_key=None):
    self.api_key = api_key
    self.watsonx_config = WatsonxConfig()
    self.watsonx_analyzer = None
    if self.watsonx_config.is_configured():
        self.watsonx_analyzer = WatsonxCodeAnalyzer(self.watsonx_config)
```

### 3. get_code_pulse Method (Lines 47-128)
```python
# ADD new parameter:
def get_code_pulse(self, directory_path, demo_mode=False, use_llm=True):
    # ... existing heuristic logic ...
    
    # NEW: After heuristic scan
    if use_llm and self.watsonx_analyzer:
        priority_files = self._prioritize_for_llm(analyzed_files)
        for file_data in priority_files:
            llm_insights = self._enhance_with_llm(file_data)
            # Merge insights
    
    return analyzed_files, total_lines_scanned
```

### 4. simulate_llm_rewrite (Lines 147-162)
```python
# REPLACE with:
def modernize_code_with_llm(self, code_text, language):
    if self.watsonx_analyzer:
        return self.watsonx_analyzer.modernize_code(code_text, language)
    else:
        # Fallback to simulation
        return self._simulate_modernization(code_text)
```

### 5. Session State (Lines 167-171)
```python
# ADD:
if 'llm_enabled' not in st.session_state: 
    st.session_state.llm_enabled = True
if 'api_costs' not in st.session_state: 
    st.session_state.api_costs = {'tokens': 0, 'cost': 0.0, 'calls': 0}
```

### 6. Sidebar (Lines 215-264)
```python
# ADD toggle:
st.divider()
st.markdown("#### LLM Analysis")
llm_enabled = st.toggle("Enable Watsonx.ai Deep Analysis", 
                        value=st.session_state.llm_enabled)
st.session_state.llm_enabled = llm_enabled

if llm_enabled and not watsonx_config.is_configured():
    st.error("⚠️ Watsonx.ai credentials not configured!")
    st.info("Set WATSONX_API_KEY and WATSONX_PROJECT_ID in .env")
```

---

## Cost Estimation Model

```mermaid
graph TD
    A[File Analysis Request] --> B{File Size}
    B -->|< 100 lines| C[~500 tokens]
    B -->|100-300 lines| D[~1500 tokens]
    B -->|> 300 lines| E[~3000 tokens]
    
    C --> F[Input Cost: $0.0005/1K]
    D --> F
    E --> F
    
    F --> G[LLM Processing]
    G --> H[Output: ~1000 tokens]
    H --> I[Output Cost: $0.0015/1K]
    
    I --> J[Total per File]
    J --> K[Small: ~$0.001]
    J --> L[Medium: ~$0.002]
    J --> M[Large: ~$0.004]
    
    style K fill:#00e676
    style L fill:#ffd600
    style M fill:#ff1744
```

**Example Audit Costs:**
- 50 files, 10 analyzed with LLM: **~$0.02**
- 200 files, 20 analyzed with LLM: **~$0.05**
- 1000 files, 50 analyzed with LLM: **~$0.15**

---

## Error Handling Flow

```mermaid
graph TD
    A[LLM Analysis Request] --> B{Credentials Valid?}
    B -->|No| C[Show Warning]
    C --> D[Use Heuristic Only]
    
    B -->|Yes| E{API Available?}
    E -->|No| F[Log Error]
    F --> D
    
    E -->|Yes| G[Send Request]
    G --> H{Response OK?}
    H -->|No| I[Retry 3x]
    I --> J{Success?}
    J -->|No| F
    J -->|Yes| K[Parse Response]
    
    H -->|Yes| K
    K --> L{Valid JSON?}
    L -->|No| M[Log Parse Error]
    M --> D
    
    L -->|Yes| N[Merge with Heuristics]
    N --> O[Return Enhanced Results]
    
    D --> P[Return Baseline Results]
    
    style C fill:#ff6b6b
    style F fill:#ff6b6b
    style M fill:#ff6b6b
    style D fill:#ffd93d
    style O fill:#6bcf7f
```

---

## Performance Optimization Strategy

```mermaid
graph LR
    A[All Files] --> B[Heuristic Filter]
    B --> C{Complexity > 70?}
    B --> D{Maintainability < 40?}
    B --> E{Security Risk > 50?}
    B --> F{Lines > 200?}
    
    C -->|Yes| G[Priority Score +3]
    D -->|Yes| G
    E -->|Yes| H[Priority Score +4]
    F -->|Yes| I[Priority Score +1]
    
    G --> J[Sort by Score]
    H --> J
    I --> J
    
    J --> K[Top 10 Files]
    K --> L[LLM Analysis]
    
    B --> M[Remaining Files]
    M --> N[Heuristic Only]
    
    L --> O[Merge Results]
    N --> O
    
    style K fill:#74b9ff
    style L fill:#fd79a8
    style N fill:#ffeaa7
```

**Benefits:**
- ⚡ 90% faster than analyzing all files
- 💰 90% cost reduction
- 🎯 Focus on critical issues
- 📊 Still provides complete coverage

---

This architecture ensures CodeClimate remains fast and cost-effective while delivering intelligent, LLM-powered insights where they matter most!
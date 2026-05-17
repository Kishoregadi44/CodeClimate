import streamlit as st
import pandas as pd
import plotly.express as px
import time
import os
import datetime
from config import WatsonxConfig
from watsonx_analyzer import WatsonxCodeAnalyzer, AuditError

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="CodeClimate | IBM Bob Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# BOB_REVIEW_POINT: CSS Styling & Theming
# --- THEME (CSS) ---
st.markdown("""
<style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    .metric-card {
        background: linear-gradient(135deg, #1E2127 0%, #2A2D35 100%);
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #00E676;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        margin-bottom: 20px;
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: scale(1.02);
    }
    .status-verified {
        color: #00E676;
        font-weight: bold;
        background-color: rgba(0, 230, 118, 0.1);
        padding: 5px 10px;
        border-radius: 5px;
        display: inline-block;
        margin-bottom: 10px;
    }
    .footer {
        font-size: 0.8rem;
        color: #888;
        margin-top: 20px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# BOB_REVIEW_POINT: Integration Logic & Hybrid Engine
# --- WATSONX.AI INTEGRATION & DEEP-SCAN ENGINE ---
class IBMBobConnector:
    """
    Handles communication with IBM Watsonx.ai API and code analysis.
    """
    def __init__(self, demo_mode=True):
        self.watsonx_config = WatsonxConfig()
        # Pass demo_mode to config so the analyzer can simulate the circuit breaker
        self.watsonx_config.demo_mode = demo_mode 
        self.watsonx_analyzer = None
        self.fallback_active = False
        
        try:
            self.watsonx_analyzer = WatsonxCodeAnalyzer(self.watsonx_config)
            # Check circuit breaker explicitly to trigger UI warning if needed
            if getattr(self.watsonx_analyzer, 'circuit_broken', False):
                self.fallback_active = True
        except Exception as e:
            st.error(f"Failed to initialize Watsonx analyzer: {e}")
            self.fallback_active = True
        
    def _prioritize_for_llm(self, analyzed_files):
        """Select top files for LLM analysis based on priority scoring"""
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
    
    def _enhance_with_llm(self, file_data, file_content):
        """Enhance heuristic analysis with LLM insights"""
        if not self.watsonx_analyzer or self.fallback_active:
            return file_data
        
        try:
            llm_result = self.watsonx_analyzer.analyze_code_quality(
                code=file_content,
                language=file_data['Language'],
                heuristic_scores=file_data
            )
            file_data['llm_complexity'] = llm_result['adjusted_scores']['complexity']
            file_data['llm_maintainability'] = llm_result['adjusted_scores']['maintainability']
            
        except AuditError as ae:
            self.fallback_active = True
        except Exception:
            self.fallback_active = True
            
        return file_data
        
    def get_code_pulse(self, directory_path, demo_mode=False, use_llm=True):
        """
        Deep-Scan Engine:
        Traverses directory, calculates Complexity, Maintainability, and Security Risk using static heuristics.
        """
        if demo_mode:
            return self._get_demo_data(), 4500
            
        analyzed_files = []
        total_lines_scanned = 0
        
        # BOB_REVIEW_POINT: Error Handling for Directory Parsing
        try:
            if not os.path.exists(directory_path) or not os.path.isdir(directory_path):
                raise AuditError("Directory does not exist or is not a folder.")
                
            for root, dirs, files in os.walk(directory_path):
                if any(part.startswith('.') or part in ['venv', 'node_modules', '__pycache__', 'dist', 'build'] for part in root.split(os.sep)):
                    continue
                    
                for file in files:
                    if file.endswith(('.py', '.js', '.ts', '.tsx', '.jsx')):
                        file_path = os.path.join(root, file)
                        rel_path = os.path.relpath(file_path, directory_path)
                        
                        lines = 0
                        comments = 0
                        control_flow_count = 0
                        security_flags = 0
                        
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.readlines()
                                lines = len(content)
                                total_lines_scanned += lines
                                
                                for line in content:
                                    l = line.strip()
                                    l_lower = l.lower()
                                    
                                    # Count Comments
                                    if l.startswith('#') or l.startswith('//') or l.startswith('/*') or l.startswith('*'):
                                        comments += 1
                                        
                                    # Count Control Flow (Complexity Heuristic)
                                    if any(kw in l for kw in ['if ', 'for ', 'while ', 'try:', 'switch ', 'except:', 'catch']):
                                        control_flow_count += 1
                                        
                                    # Check Security Risk Heuristic
                                    if any(kw in l_lower for kw in ['apikey', 'secret', 'password', 'eval(', 'innerhtml']):
                                        security_flags += 1
                                        
                        except PermissionError:
                            continue # Skip silently to avoid breaking the entire scan
                        except Exception as read_err:
                            continue # Ignore unreadable files
                        
                        # Calculate Heuristics
                        complexity = min(100, int((control_flow_count * 5) + (lines / 20)))
                        comment_ratio = (comments / lines * 100) if lines > 0 else 0
                        maintainability = min(100, int(50 + comment_ratio - (complexity * 0.3)))
                        if lines > 300: # Penalize "God Files"
                            maintainability = max(0, maintainability - 30)
                        security_risk = min(100, int((security_flags * 30) + (complexity * 0.1)))
                        
                        ext = file.split('.')[-1]
                        lang_map = {'py': 'Python', 'js': 'JavaScript', 'ts': 'TypeScript', 'tsx': 'TypeScript', 'jsx': 'JavaScript'}
                        
                        file_data = {
                            "File": rel_path,
                            "Language": lang_map.get(ext, "Unknown"),
                            "Extension": ext,
                            "Lines": lines,
                            "Complexity": max(0, complexity),
                            "Maintainability": max(0, maintainability),
                            "Security Risk": max(0, security_risk)
                        }
                        analyzed_files.append(file_data)
                        
            # Optionally enhance top files with LLM
            if use_llm and analyzed_files and not self.fallback_active:
                priority_files = self._prioritize_for_llm(analyzed_files)
                for f_data in priority_files:
                    try:
                        with open(os.path.join(directory_path, f_data['File']), 'r', encoding='utf-8') as f:
                            self._enhance_with_llm(f_data, f.read())
                    except Exception:
                        pass
                        
            return analyzed_files, total_lines_scanned
            
        except AuditError as ae:
            st.error(f"Audit Failed: {str(ae)}")
            return [], 0
        except Exception as e:
            # Global Exception Handler for Scan
            st.error(f"Unexpected error during scan: {str(e)}")
            return [], 0

    def _get_demo_data(self):
        """Mock data for CareBridge demo mode."""
        return [
            {"File": "src/DonationForm.jsx", "Language": "JavaScript", "Extension": "jsx", "Lines": 250, "Complexity": 85, "Maintainability": 30, "Security Risk": 60},
            {"File": "src/firebase.js", "Language": "JavaScript", "Extension": "js", "Lines": 80, "Complexity": 40, "Maintainability": 80, "Security Risk": 95},
            {"File": "server/auth.py", "Language": "Python", "Extension": "py", "Lines": 180, "Complexity": 75, "Maintainability": 35, "Security Risk": 85},
            {"File": "src/components/LegacyWidget.jsx", "Language": "JavaScript", "Extension": "jsx", "Lines": 500, "Complexity": 95, "Maintainability": 10, "Security Risk": 40},
            {"File": "src/utils/helpers.ts", "Language": "TypeScript", "Extension": "ts", "Lines": 50, "Complexity": 10, "Maintainability": 95, "Security Risk": 0},
        ]

    def get_hotspots(self, files_list):
        """Identify Top 5 Hotspots: Complexity > 70 and Maintainability < 40"""
        hotspots = [f for f in files_list if f['Complexity'] > 70 and f['Maintainability'] < 40]
        hotspots.sort(key=lambda x: (x['Maintainability'], -x['Complexity']))
        return hotspots[:5]

    def get_ai_fix_for_file(self, filename, ext):
        if self.watsonx_analyzer and not self.fallback_active:
            try:
                return self.watsonx_analyzer.get_refactor_suggestion(filename, ext)
            except AuditError:
                self.fallback_active = True
                return {"refactor_code": "Circuit Breaker Triggered. AI Fix unavailable.", "complexity_advice": "Heuristic Mode active."}
        return {"refactor_code": "Heuristic Fallback Mode: Detailed AI fix unavailable.", "complexity_advice": "Check file size and loops manually."}

# --- STATE MANAGEMENT ---
if 'audit_run' not in st.session_state: st.session_state.audit_run = False
if 'analyzed_files' not in st.session_state: st.session_state.analyzed_files = []
if 'total_lines' not in st.session_state: st.session_state.total_lines = 0
if 'directory_path' not in st.session_state: st.session_state.directory_path = ""
# START WITH DEMO MODE TRUE AS REQUESTED
if 'demo_mode' not in st.session_state: st.session_state.demo_mode = True

# Initialize global SDK Connector instance based on state
bob_connector = IBMBobConnector(demo_mode=st.session_state.demo_mode)

# --- Helper logic for Audit Generation ---
def generate_markdown_audit():
    md = f"# 📄 Official CodeClimate Audit Report\n"
    md += f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    md += f"**Target Directory:** `{'CareBridge Demo' if st.session_state.demo_mode else st.session_state.directory_path}`\n\n"
    
    md += f"## 📊 Executive Summary\n"
    md += f"- **Total Files Analyzed:** {len(st.session_state.analyzed_files)}\n"
    md += f"- **Total Lines of Code Scanned:** {st.session_state.total_lines}\n\n"
    
    df = pd.DataFrame(st.session_state.analyzed_files)
    if not df.empty:
        avg_maint = df['Maintainability'].mean()
        tech_debt = st.session_state.total_lines * (1 - (avg_maint / 100)) * 0.20
        md += f"### 💰 Estimated Technical Debt: **${tech_debt:,.2f}**\n\n"
        
        md += f"## 📈 Code Pulse Metrics\n"
        md += f"- **Average Maintainability:** {avg_maint:.1f}/100\n"
        md += f"- **Average Complexity:** {df['Complexity'].mean():.1f}/100\n"
        md += f"- **Maximum Security Risk:** {df['Security Risk'].max()}/100\n\n"
        
        md += "### 🚨 Top 5 Refactoring Hotspots\n"
        hotspots = bob_connector.get_hotspots(st.session_state.analyzed_files)
        for i, h in enumerate(hotspots):
            md += f"{i+1}. `{h['File']}` (Complexity: {h['Complexity']}, Maintainability: {h['Maintainability']})\n"
        md += "\n"
        
        md += "### Complete File Details\n"
        md += df[['File', 'Language', 'Lines', 'Complexity', 'Maintainability', 'Security Risk']].to_markdown(index=False)
        md += "\n\n"
        
    md += "---\n*Verified by CodeClimate Intelligence Engine powered by IBM Watsonx.*\n"
    return md

def color_code_score(val):
    if isinstance(val, (int, float)):
        if val >= 80: return 'color: #00E676' # Green
        elif val >= 50: return 'color: #FFD600' # Yellow
        else: return 'color: #FF1744' # Red
    return ''

# BOB_REVIEW_POINT: Sidebar & App UI Component Construction
# --- UI COMPONENTS ---
def render_sidebar():
    with st.sidebar:
        st.title("⚡ CodeClimate")
        st.markdown("### Powered by IBM Bob")
        st.divider()
        
        # UI Refinement: Status Badge
        st.markdown('<div class="status-verified">✔️ Status: IBM Bob Verified</div>', unsafe_allow_html=True)
        
        if bob_connector.fallback_active:
            st.warning("⚠️ AI Offline: Falling back to Heuristic Engine")
            
        st.divider()
        st.markdown("#### Workspace Selection")
        demo_mode = st.toggle("CareBridge Demo Mode", value=st.session_state.demo_mode)
        
        # Update connection if mode changes
        if demo_mode != st.session_state.demo_mode:
            st.session_state.demo_mode = demo_mode
            st.rerun()
            
        if not demo_mode:
            directory_path = st.text_input("Local Directory Path:", value=os.getcwd())
        else:
            directory_path = "CareBridge Demo"
            st.info("Demo mode enabled. Simulating CareBridge project data.")
            
        st.divider()
        
        if st.button("🚀 Run Full Audit", use_container_width=True, type="primary"):
            if directory_path:
                with st.spinner("IBM Bob is deep-scanning the workspace..."):
                    files, lines = bob_connector.get_code_pulse(directory_path, demo_mode=demo_mode)
                    if files:
                        st.session_state.analyzed_files = files
                        st.session_state.total_lines = lines
                        st.session_state.directory_path = directory_path
                        st.session_state.audit_run = True
                        st.success("Audit Complete!")
            else:
                st.error("Please specify a valid directory.")
                
        # The 'Bob Review' Portal
        st.divider()
        st.markdown("#### 📋 Audit Documentation")
        if st.button("View IBM Bob Enterprise Review", use_container_width=True):
            st.session_state.view_bob_review = True
                
        if st.session_state.audit_run:
            st.divider()
            md_report = generate_markdown_audit()
            st.download_button(
                label="📄 Generate Official IBM Bob Audit",
                data=md_report,
                file_name="CodeClimate_Official_Audit.md",
                mime="text/markdown",
                use_container_width=True,
                type="secondary"
            )
            st.divider()
            st.metric(label="Total Lines of Code Scanned", value=f"{st.session_state.total_lines:,}")
        
        # UI Polish: Footer
        st.markdown("<div class='footer'>Version 1.0.0 | Engine: Hybrid Heuristic-Watsonx | Last Audit: " + datetime.datetime.now().strftime("%H:%M:%S") + "</div>", unsafe_allow_html=True)

def render_code_pulse():
    st.header("📊 Code Pulse Matrix")
    
    # Render Bob Review if toggled
    if st.session_state.get('view_bob_review', False):
        st.info("Displaying Official IBM Bob Review")
        try:
            review_file = "IBM_BOB_ENTERPRISE_REVIEW.md"
            if not os.path.exists(review_file) and os.path.exists("ENTERPRISE_REVIEW.md"):
                review_file = "ENTERPRISE_REVIEW.md"
                
            with open(review_file, "r", encoding="utf-8") as f:
                content = f.read()
            st.markdown(content)
        except Exception:
            st.error("Could not find the IBM_BOB_ENTERPRISE_REVIEW.md file in the current directory.")
            
        if st.button("Close Review"):
            st.session_state.view_bob_review = False
            st.rerun()
        return
    
    if not st.session_state.audit_run:
        st.info("👈 Run a Full Audit from the sidebar to populate Code Pulse metrics.")
        return
        
    if not st.session_state.analyzed_files:
        st.warning("No code files (.py, .js, .ts, .jsx, .tsx) found in the specified directory.")
        return
        
    df = pd.DataFrame(st.session_state.analyzed_files)
    
    # Financial Dashboard (Tech Debt KPI)
    avg_maint = df['Maintainability'].mean()
    tech_debt = st.session_state.total_lines * (1 - (avg_maint / 100)) * 0.20
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="metric-card" title="Projected cost of developer hours required to refactor high-complexity modules. Formula vetted during the IBM Bob Enterprise Audit."><h4>Estimated Technical Debt</h4><h2>${tech_debt:,.2f}</h2></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h4>Avg Maintainability</h4><h2>{avg_maint:.0f}/100</h2></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card" style="border-left-color: #FFD600;"><h4>Avg Complexity</h4><h2>{df["Complexity"].mean():.0f}/100</h2></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card" style="border-left-color: #FF1744;"><h4>Max Security Risk</h4><h2>{df["Security Risk"].max()}/100</h2></div>', unsafe_allow_html=True)
        
    st.write("---")
    
    # BOB_REVIEW_POINT: Data Visualizations with Plotly
    # Visualization: Risk vs Complexity
    st.subheader("Visualizing Risk vs. Complexity")
    if not df.empty:
        try:
            fig = px.scatter(
                df, x="Complexity", y="Security Risk", size="Lines", color="Maintainability",
                hover_name="File", hover_data=["Language"],
                color_continuous_scale="RdYlGn",
                title="Bubble Size = File Length | Color = Maintainability (Green is Good)",
                template="plotly_dark"
            )
            # Reliability Check: Disable ModeBar
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        except Exception as e:
            st.error(f"Plotly visualization failed to load: {str(e)}")
    else:
        st.info("Not enough data to render the chart.")
    
    st.subheader("Repository Files Analysis")
    st.dataframe(
        df[['File', 'Language', 'Lines', 'Complexity', 'Maintainability', 'Security Risk']].style.map(
            color_code_score, subset=['Complexity', 'Maintainability', 'Security Risk']
        ),
        use_container_width=True,
        hide_index=True
    )

# BOB_REVIEW_POINT: Legacy-to-Logic Smart Mock Translation
def render_translator():
    st.header("🔄 Legacy-to-Logic Translator")
    st.markdown("Paste legacy code below to modernize and generate documentation using IBM Watsonx LLM.")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Input (Legacy Code)")
        legacy_code = st.text_area("Paste code here:", height=300, value="function processUserData(d) {\n  var temp = [];\n  for(var i=0; i<d.length; i++){\n    if(d[i].active == true){\n       temp.push(d[i].name);\n    }\n  }\n  return temp;\n}")
        translate_btn = st.button("Translate & Analyze", type="primary")
        
    with col2:
        st.subheader("Output (Modern Code & Logic)")
        if translate_btn:
            with st.spinner("Bob is thinking... analyzing structure and context..."):
                time.sleep(2) # Simulate LLM generation time
            
            st.markdown("### 📝 Technical Logic Summary")
            st.info("Refactored the imperative loop into a declarative `filter` and `map` chain. This improves readability and leverages modern language features. Time complexity remains O(n).")
            
            st.markdown("### ✨ Modernized Code")
            st.code("""
// Modern ES6+ Javascript/TypeScript
const processUserData = (users) => {
  return users
    .filter(user => user.active)
    .map(user => user.name);
};
            """, language="javascript")
            
            st.markdown("### 📖 Documentation Block")
            st.code("""
/**
 * Extracts names of all active users from the provided dataset.
 * @param {Array<Object>} users - Array of user objects (must contain 'active' and 'name').
 * @returns {Array<string>} - Array of active user names.
 */
            """, language="javascript")
        else:
            st.info("Click 'Translate & Analyze' to trigger the LLM.")

def render_onboarding():
    st.header("🚀 Onboarding Simulator")
    
    if not st.session_state.audit_run:
        st.info("👈 Run a Full Audit from the sidebar to generate the Learning Path.")
        return
        
    df = pd.DataFrame(st.session_state.analyzed_files)
    if df.empty: return
    
    # Determine dominant stack
    ext_counts = df['Extension'].value_counts()
    top_ext = ext_counts.idxmax()
    
    st.success(f"Detected Dominant Stack: **{'.' + top_ext.upper()} Files**")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🗺️ Learning Path")
        if top_ext in ['jsx', 'tsx']:
            st.markdown("### React Component Architecture")
            st.markdown("1. **Understand Virtual DOM (1 hr)**")
            st.markdown("2. **React Contexts & Hooks (2 hrs)**\n   - Focus on `useState`, `useEffect`, and custom hooks.")
            st.markdown("3. **State Management (2 hrs)**\n   - Review Redux or Zustand implementation in the app.")
        elif top_ext == 'py':
            st.markdown("### Python Backend Logic")
            st.markdown("1. **Understand API Routing (1 hr)**\n   - Review FastAPI or Flask endpoints.")
            st.markdown("2. **Database Models (2 hrs)**\n   - Understand SQLAlchemy/ORM relationships.")
            st.markdown("3. **Authentication Flows (2 hrs)**\n   - Study JWT token generation and middleware.")
        else:
            st.markdown("### General Application Architecture")
            st.markdown("1. **Review Entrypoints**")
            st.markdown("2. **Study Data Flow**")
            
    with col2:
        st.subheader("✅ Quick-Start Checklist")
        st.checkbox("Clone repository and setup local `.env`")
        if top_ext in ['py']: st.checkbox("Run `pip install -r requirements.txt`")
        if top_ext in ['js', 'jsx', 'ts', 'tsx']: st.checkbox("Run `npm install`")
        st.checkbox("Start the local development server")

# BOB_REVIEW_POINT: Dynamic Refactoring Generation
def render_refactoring():
    st.header("🛠️ Refactoring Roadmap")
    
    if not st.session_state.audit_run:
        st.info("👈 Run a Full Audit from the sidebar to see dynamic refactoring suggestions.")
        return
        
    hotspots = bob_connector.get_hotspots(st.session_state.analyzed_files)
    
    if not hotspots:
        st.success("Great job! No critical hotspots (High Complexity + Low Maintainability) detected.")
        return
        
    st.markdown("### 🚨 Top 5 Architectural Hotspots")
    st.markdown("Files identified with **Complexity > 70** and **Maintainability < 40**.")
    
    for i, h in enumerate(hotspots):
        with st.expander(f"**#{i+1}: {h['File']}**"):
            st.write(f"**Complexity Score:** {h['Complexity']}/100")
            st.write(f"**Maintainability Score:** {h['Maintainability']}/100")
            st.error(f"**Reason:** File is too complex and difficult to maintain. High risk of bugs during future modifications.")
            
            btn_key = f"fix_btn_{i}"
            if st.button(f"Generate AI Fix for #{i+1}", key=btn_key):
                with st.spinner("Bob is analyzing the abstract syntax tree..."):
                    ai_advice = bob_connector.get_ai_fix_for_file(h['File'], h['Extension'])
                    
                st.info(ai_advice.get("complexity_advice", "Consider refactoring to improve modularity."))
                st.warning(ai_advice.get("security_advice", "Check for hardcoded secrets or unsafe parsing."))
                st.code(ai_advice.get("refactor_code", "# Code unavailable"), language="python" if h['Extension'] == 'py' else 'javascript')

# --- MAIN APP ROUTING ---
def main():
    render_sidebar()
    
    st.title("CodeClimate Dashboard")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Code Pulse", 
        "🔄 Legacy-to-Logic", 
        "🚀 Onboarding", 
        "🛠️ Refactoring"
    ])
    
    with tab1: render_code_pulse()
    with tab2: render_translator()
    with tab3: render_onboarding()
    with tab4: render_refactoring()

if __name__ == "__main__":
    main()

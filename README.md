# ⚡ CodeClimate: Enterprise Developer Intelligence

The AI command center for enterprise code health. CodeClimate bridges the gap between engineering and management. By scanning repositories and translating bad code into a dollar amount of Technical Debt, we allow CTOs to prioritize refactoring not just as a chore, but as a financial necessity. Powered by IBM Watsonx, we even automate the refactoring process.

## 🚀 The IBM Bob Audit

CodeClimate underwent a 700+ line enterprise-level review by IBM Bob. While our architecture was rated 'Excellent' for its hybrid fallback logic, Bob provided a roadmap for Phase 2 scaling, including Circuit Breakers and Retry Logic. 

You can view the full report inside the app or by reading `IBM_BOB_ENTERPRISE_REVIEW.md`.

## 🛠️ How to Run

1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the dashboard:
   ```bash
   python -m streamlit run app.py
   ```

## 🎥 Hackathon Demo Note
CodeClimate defaults to **"CareBridge Demo Mode"** to instantly show the power of the dashboard without needing to scan your local drive. Enjoy the intelligent AI insights!
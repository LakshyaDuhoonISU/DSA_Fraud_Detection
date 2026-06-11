"""
app.py
======
Fraud Transaction Network Detector — Main Streamlit Application

This is the entry point for the application.

Session State Keys Used:
    'df'          : The loaded transaction DataFrame
    'graph'       : The built adjacency list graph
    'dfs_done'    : Whether DFS traversal has been run
    'dfs_start'   : The starting account for DFS
    'fraud_done'  : Whether fraud analysis has been run
    'analysis'    : The full fraud analysis result dict

Sections:
    1. Upload CSV
    2. Transaction Table
    3. Graph Visualization
    4. DFS Traversal Output + Step-by-Step Panel
    5. Fraud Detection Results
    6. Generated Alerts
"""

import streamlit as st
import pandas as pd

# ── Import our custom modules ──────────────────────────────────────────────────
from modules.graph_builder    import build_graph, get_all_accounts
from modules.fraud_detector   import analyze_fraud, FRAUD_RISK_THRESHOLD
from modules.alert_generator  import generate_alerts
from modules.graph_visualizer import draw_graph
from modules.dfs_detector     import dfs as run_dfs

# ── Page Configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title = "Fraud Transaction Network Detector",
    page_icon  = "🔍",
    layout     = "wide",
)

# ── Initialise session state defaults ─────────────────────────────────────────
# This block runs on every rerun but only sets values the FIRST time
for key, default in [
    ("df",          None),
    ("graph",       None),
    ("dfs_done",    False),
    ("dfs_start",   None),
    ("fraud_done",  False),
    ("analysis",    None),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ── Custom CSS for a cleaner look ───────────────────────────────────────────────
st.markdown("""
<style>
    /* Main header gradient */
    .main-title {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.6rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #7F8C8D;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    /* Section headers */
    .section-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: #ECF0F1;
        border-left: 4px solid #667eea;
        padding-left: 10px;
        margin: 1rem 0 0.5rem 0;
    }
    /* DFS Step Box */
    .step-box {
        background: #1E2329;
        border: 1px solid #2D3748;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 4px 0;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
        color: #E2E8F0;
    }
    /* Alert boxes */
    .alert-high {
        background: linear-gradient(135deg, #c0392b22, #e74c3c22);
        border: 1px solid #e74c3c;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }
    .alert-medium {
        background: linear-gradient(135deg, #e67e2222, #f39c1222);
        border: 1px solid #f39c12;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }
    .alert-low {
        background: linear-gradient(135deg, #27ae6022, #2ecc7122);
        border: 1px solid #2ecc71;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
    }
    /* Info pill */
    .info-pill {
        display: inline-block;
        background: #2D3748;
        color: #A0AEC0;
        border-radius: 20px;
        padding: 2px 12px;
        font-size: 0.8rem;
        margin: 2px;
    }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="main-title">🔍 Fraud Transaction Network Detector</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Graph-based fraud detection using Depth-First Search (DFS) traversal</div>', unsafe_allow_html=True)

with st.expander("ℹ️  How does this work? (DSA Concept Overview)", expanded=False):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
**Graph Data Structure**
- Each **bank account** = a graph node
- Each **transaction** = a directed edge (A → B)
- Stored as an **adjacency list**

**DFS Traversal**
- Explores as deep as possible along one path
- Uses a **stack** (LIFO) to track next nodes
- Tracks **visited** nodes to avoid loops
        """)
    with col2:
        st.markdown("""
**Fraud Detection Rules**
| Rule | Trigger | Risk Score |
|------|---------|-----------| 
| Long Chain | Path length > 5 | +40 |
| Cycle | Money returns to source | +50 |

**Alert Threshold**
- Total risk score **> 70** → 🚨 FRAUD ALERT
        """)

st.divider()

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1: CSV UPLOAD
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">📁  Step 1 — Upload Transaction CSV</div>', unsafe_allow_html=True)

col_upload, col_sample = st.columns([2, 1])

with col_upload:
    uploaded_file = st.file_uploader(
        label = "Upload your transaction CSV file",
        type  = ["csv"],
        help  = "File must have columns: sender, receiver, amount",
        key   = "csv_uploader",
    )

with col_sample:
    st.markdown("**Don't have a file? Use our sample:**")
    with open("data/sample_transactions.csv", "r") as f:
        sample_csv_content = f.read()

    st.download_button(
        label     = "⬇️  Download Sample CSV",
        data      = sample_csv_content,
        file_name = "sample_transactions.csv",
        mime      = "text/csv",
    )

    # "Load Sample Data" stores the DataFrame directly into session_state
    if st.button("▶️  Load Sample Data", key="load_sample"):
        loaded_df = pd.read_csv("data/sample_transactions.csv")
        st.session_state["df"]         = loaded_df
        st.session_state["graph"]      = build_graph(loaded_df)
        st.session_state["dfs_done"]   = False   # Reset downstream results
        st.session_state["fraud_done"] = False
        st.session_state["analysis"]   = None
        st.success("✅  Sample transaction data loaded successfully!")

# ── Handle file upload (persists into session_state too) ──────────────────────
if uploaded_file is not None:
    try:
        loaded_df = pd.read_csv(uploaded_file)
        required_cols = {"sender", "receiver", "amount"}
        if not required_cols.issubset(set(loaded_df.columns.str.lower())):
            st.error(f"❌  CSV must have columns: {required_cols}. Found: {list(loaded_df.columns)}")
        else:
            loaded_df.columns = loaded_df.columns.str.lower()
            # Only update state if it's a new file (avoid re-processing on every rerun)
            if not loaded_df.equals(st.session_state.get("df")):
                st.session_state["df"]         = loaded_df
                st.session_state["graph"]      = build_graph(loaded_df)
                st.session_state["dfs_done"]   = False
                st.session_state["fraud_done"] = False
                st.session_state["analysis"]   = None
            st.success(f"✅  File uploaded! {len(loaded_df)} transactions found.")
    except Exception as e:
        st.error(f"❌  Error reading CSV: {e}")

# ══════════════════════════════════════════════════════════════════════════════
# Only show the rest of the UI if we have data in session state
# ══════════════════════════════════════════════════════════════════════════════
df    = st.session_state["df"]
graph = st.session_state["graph"]

if df is not None and graph is not None:

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 2: TRANSACTION TABLE
    # ════════════════════════════════════════════════════════════════════════
    st.markdown('<div class="section-header">📊  Step 2 — Transaction Data</div>', unsafe_allow_html=True)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Transactions", len(df))
    with m2:
        unique_accounts = len(set(df["sender"].tolist() + df["receiver"].tolist()))
        st.metric("Unique Accounts", unique_accounts)
    with m3:
        st.metric("Total Amount Moved", f"₹{df['amount'].sum():,.0f}")
    with m4:
        st.metric("Avg Transaction", f"₹{df['amount'].mean():,.0f}")

    st.dataframe(
        df.style.format({"amount": "₹{:,.0f}"}),
        width               = 'stretch',
        height              = 250,
    )

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 3: GRAPH VISUALIZATION (shown immediately on data load)
    # ════════════════════════════════════════════════════════════════════════
    accounts = get_all_accounts(graph)

    st.markdown('<div class="section-header">🕸️  Step 3 — Transaction Graph</div>', unsafe_allow_html=True)
    st.caption(f"Nodes (accounts): {len(accounts)}  •  Accounts: {', '.join(accounts)}")

    # Draw and display graph immediately — no button required
    fig = draw_graph(graph)
    st.pyplot(fig, width='stretch')

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 4: DFS TRAVERSAL
    # ════════════════════════════════════════════════════════════════════════
    st.markdown('<div class="section-header">🔎  Step 4 — DFS Traversal</div>', unsafe_allow_html=True)

    selected_start = st.selectbox(
        label   = "Select starting account for DFS traversal:",
        options = accounts,
        index   = 0,
        key     = "dfs_start_select",
    )

    if st.button("▶️  Run DFS Traversal", key="run_dfs_btn", type="primary"):
        # Store which node to start from, mark DFS as done
        st.session_state["dfs_done"]  = True
        st.session_state["dfs_start"] = selected_start

    # Show DFS results if we've run it
    if st.session_state["dfs_done"]:
        start_node = st.session_state["dfs_start"]
        dfs_result = run_dfs(graph, start_node)

        left_col, right_col = st.columns([1, 1])

        with left_col:
            st.markdown("**DFS Result Summary**")
            st.markdown(f"- **Starting Account:** `{start_node}`")
            st.markdown(f"- **Traversal Path:** `{' → '.join(dfs_result['path'])}`")
            st.markdown(f"- **Accounts Visited:** `{sorted(dfs_result['visited'])}`")
            st.markdown(f"- **Chain Length:** `{dfs_result['chain_length']}`")

            if dfs_result["chain_length"] > 5:
                st.warning(f"⚠️  Chain length {dfs_result['chain_length']} exceeds safe threshold of 5!")
            else:
                st.success(f"✅  Chain length {dfs_result['chain_length']} is within safe limits.")

        with right_col:
            # ── DFS Step-by-Step Traversal Panel ──────────────────────────
            st.markdown("**🪜  DFS Step-by-Step Traversal**")
            st.caption("Watch how DFS explores each account one at a time:")

            for step in dfs_result["steps"]:
                st.markdown(
                    f'<div class="step-box">{step}</div>',
                    unsafe_allow_html=True,
                )

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 5: FRAUD DETECTION
    # ════════════════════════════════════════════════════════════════════════
    st.markdown('<div class="section-header">🚨  Step 5 — Fraud Detection Analysis</div>', unsafe_allow_html=True)

    if st.button("🔍  Run Full Fraud Analysis", key="run_fraud_btn", type="primary"):
        # Run analysis and cache result in session_state
        with st.spinner("Analysing transaction graph for suspicious patterns..."):
            st.session_state["analysis"]   = analyze_fraud(graph)
            st.session_state["fraud_done"] = True

    if st.session_state["fraud_done"] and st.session_state["analysis"] is not None:
        analysis    = st.session_state["analysis"]
        findings    = analysis["findings"]
        total_score = analysis["total_score"]
        is_fraud    = analysis["is_fraud"]
        dfs_results = analysis["dfs_results"]

        # ── Overall Result Banner ──────────────────────────────────────────
        if is_fraud:
            st.error(f"🚨  FRAUD DETECTED — Overall Risk Score: **{total_score}** (threshold: {FRAUD_RISK_THRESHOLD})")
        else:
            st.success(f"✅  No Major Fraud Detected — Overall Risk Score: **{total_score}** (threshold: {FRAUD_RISK_THRESHOLD})")

        # ── Metrics ────────────────────────────────────────────────────────
        mc1, mc2, mc3, mc4 = st.columns(4)
        with mc1:
            st.metric("Total Findings", len(findings))
        with mc2:
            cycles = [f for f in findings if "Cycle" in f["fraud_type"]]
            st.metric("Cycles Detected", len(cycles))
        with mc3:
            long_chains = [f for f in findings if "Long" in f["fraud_type"]]
            st.metric("Long Chains", len(long_chains))
        with mc4:
            st.metric("Risk Score", total_score)

        st.divider()

        # ── All DFS Traversal Results ──────────────────────────────────────
        st.markdown("**All DFS Traversals Performed:**")
        for idx, res in enumerate(dfs_results):
            with st.expander(
                f"DFS #{idx+1} — Start: `{res['start']}` | Path length: {res['chain_length']}",
                expanded=(idx == 0),
            ):
                st.markdown(f"**Path:** `{' → '.join(res['path'])}`")
                st.markdown(f"**Visited:** `{sorted(res['visited'])}`")

        st.divider()

        # ════════════════════════════════════════════════════════════════
        # SECTION 6: FRAUD ALERTS
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="section-header">🔔  Step 6 — Fraud Alerts</div>', unsafe_allow_html=True)

        if not findings:
            st.info("ℹ️  No suspicious patterns detected in the uploaded transactions.")
        else:
            alerts = generate_alerts(findings)

            for i, alert in enumerate(alerts, 1):
                severity     = alert["severity"]
                fraud_type   = alert["fraud_type"]
                risk_score   = alert["risk_score"]
                accounts_str = alert["accounts"]
                reason       = alert["reason"]

                if severity == "HIGH":
                    icon      = "🔴"
                    css_class = "alert-high"
                elif severity == "MEDIUM":
                    icon      = "🟠"
                    css_class = "alert-medium"
                else:
                    icon      = "🟢"
                    css_class = "alert-low"

                st.markdown(f"""
<div class="{css_class}">
    <strong>{icon}  ALERT #{i} — {fraud_type}</strong>
    <br/><br/>
    <span class="info-pill">Severity: {severity}</span>
    <span class="info-pill">Risk Score: {risk_score}</span>
    <br/><br/>
    <strong>Accounts Involved:</strong><br/>
    <code>{accounts_str}</code>
    <br/><br/>
    <strong>Reason:</strong><br/>
    {reason}
</div>
""", unsafe_allow_html=True)

        st.divider()

        # ── Updated Graph with Fraud Highlights ───────────────────────────
        st.markdown('<div class="section-header">🕸️  Transaction Graph — Fraud Highlighted</div>', unsafe_allow_html=True)
        st.caption("Blue = Normal  •  Red = Cycle detected  •  Orange = Long chain")

        cycle_paths = [f["chain"] for f in findings if "Cycle" in f["fraud_type"]]
        chain_paths = [f["chain"] for f in findings if "Long"  in f["fraud_type"]]

        fig_fraud = draw_graph(
            graph,
            highlight_cycles = cycle_paths if cycle_paths else None,
            highlight_chains = chain_paths if chain_paths else None,
        )
        st.pyplot(fig_fraud, width='stretch')

else:
    # ── Welcome / placeholder state ────────────────────────────────────────
    st.info("👆  Upload a CSV file or load the sample data to begin fraud analysis.")
    st.markdown("**Expected CSV Format:**")
    st.code("""sender,receiver,amount
A,B,10000
B,C,10000
C,D,10000
D,E,10000
""", language="csv")

# ── Footer ─────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<center><small>Fraud Transaction Network Detector • DSA Project • Built with Streamlit + NetworkX</small></center>",
    unsafe_allow_html=True,
)

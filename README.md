# 🔍 Fraud Transaction Network Detector

A DSA-based banking fraud detection system that uses a **Graph** data structure and **Depth-First Search (DFS)** traversal to detect suspicious transaction chains between bank accounts.

---

## 🧠 DSA Concepts Used

| Concept | Usage |
|--------|-------|
| **Graph (Adjacency List)** | Represent accounts (nodes) and transactions (directed edges) |
| **DFS Traversal** | Explore transaction chains from any starting account |
| **Cycle Detection** | Detect money returning to its source via recursion stack |
| **Stack (LIFO)** | Iterative DFS implementation |

---

## 🚨 Fraud Detection Rules

| Rule | Trigger | Risk Score |
|------|---------|-----------|
| Long Transaction Chain | Path length > 5 accounts | +40 |
| Circular Transaction | Money returns to source account | +50 |
| **FRAUD ALERT** | **Total score > 70** | **🚨** |

---

## 📁 Project Structure

```
FraudTransactionDetector/
│
├── app.py                      # Main Streamlit application
│
├── data/
│   └── sample_transactions.csv # Sample transaction data
│
├── modules/
│   ├── __init__.py
│   ├── graph_builder.py        # CSV → Adjacency list graph
│   ├── dfs_detector.py         # DFS traversal algorithm
│   ├── fraud_detector.py       # Fraud detection rules
│   ├── alert_generator.py      # Format fraud alerts
│   └── graph_visualizer.py     # NetworkX + Matplotlib visualization
│
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the App
```bash
streamlit run app.py
```

### 3. Use the App
1. Upload a CSV file **or** click **Load Sample Data**
2. View the transaction table and summary metrics
3. Select a starting account and click **Run DFS Traversal**
4. Watch the **Step-by-Step DFS Panel** show each account visited
5. Click **Run Full Fraud Analysis** to detect fraud
6. View color-coded alerts and the transaction graph

---

## 📊 Sample CSV Format

```csv
sender,receiver,amount
A,B,10000
B,C,10000
C,D,10000
D,E,10000
X,Y,5000
Y,Z,5000
Z,X,5000
```

---

## 📖 Module Descriptions

### `graph_builder.py`
- Reads the transaction DataFrame
- Builds a directed adjacency list graph
- Every account appears as a node even if only receiving

### `dfs_detector.py`
- Implements iterative DFS using an explicit stack
- Returns visited nodes, traversal path, chain length, and step-by-step log
- `dfs_all_nodes()` handles disconnected graphs

### `fraud_detector.py`
- **`detect_long_chain(path)`** — flags paths longer than 5
- **`detect_cycle(graph)`** — uses recursion stack to find cycles
- **`calculate_risk_score(findings)`** — sums individual risk scores
- **`analyze_fraud(graph)`** — full pipeline: DFS + all rules + scoring

### `alert_generator.py`
- Converts raw findings into display-ready alert dicts
- Assigns severity labels: HIGH / MEDIUM / LOW

### `graph_visualizer.py`
- Uses NetworkX DiGraph + Matplotlib
- Color codes: Blue (normal), Red (cycle), Orange (long chain)
- Returns a Figure for `st.pyplot()`

---

## Screenshots
![alt text](<Screenshot 2026-06-12 at 00.06.53.png>)
![alt text](<Screenshot 2026-06-12 at 00.07.04.png>)
![alt text](<Screenshot 2026-06-12 at 00.07.26.png>)
![alt text](<Screenshot 2026-06-12 at 00.07.44.png>)
![alt text](<Screenshot 2026-06-12 at 00.07.56.png>)
![alt text](<Screenshot 2026-06-12 at 00.08.08.png>)
![alt text](<Screenshot 2026-06-12 at 00.08.19.png>)
# AI-Powered Support Ticket Triage

A complete full-stack application designed to automate the triage of customer support tickets using a purely local, deterministic NLP engine. Built without external APIs to ensure maximum privacy, lowest latency, and strict constraint adherence.

## 🚀 Setup Instructions & Execution

### Prerequisites
- Docker & Docker Compose

### Running Locally

1. Clone the repository and navigate to the root directory `ticket-triage`.
2. Start the isolated environment:
```bash
docker-compose up --build
```
3. Access the interfaces:
   - **Frontend UI**: [http://localhost:3000](http://localhost:3000)
   - **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

*(Note: Data is persisted across container restarts using a localized SQLite volume mount `./backend/data`)*

---

## ✨ Features (Requirement Coverage)

This application fulfills all aspects of the assignment:
- **Full-Stack Separation**: Distinct API Backend and UI Frontend.
- **Local Rule-Based Triage**: Categorizes mapping, flags priorities, extracts keywords, and computes confidence using a scalable deterministic tree.
- **RESTful Endpoints**: Built with FastAPI.
- **ACID Database Integration**: SQLite with SQLAlchemy ORM.
- **Dockerized**: Fully orchestrated with Docker Compose.

### 📋 Requirement Coverage Mapping Table

| Requirement | Implementation Component | Status |
|---|---|---|
| REST API endpoints (`POST` & `GET`) | `backend/app/api/routes.py` | ✅ Fully Implemented |
| Persist to Database | SQLite via SQLAlchemy (`models.py`) | ✅ Fully Implemented |
| Rule-Based Classification | `backend/app/analyzer/nlp.py` via `rules.json` | ✅ Fully Implemented |
| Custom Rule/Twist | Security escalation triggers `P0` (`nlp.py`) | ✅ Fully Implemented |
| Confidence Score | Smart scaling formula `0.5 + categories + urgency` | ✅ Fully Implemented |
| Frontend Interface | React + Vite (`App.jsx`) | ✅ Fully Implemented |
| Meaningful Error Handling | Pydantic Schema Validation & UI Alerts | ✅ Fully Implemented |
| Testing (Unit Tests) | `backend/tests/test_nlp.py` covering all edge cases | ✅ Fully Implemented |

---

## 🏗️ Architecture & Structural Design

### API Structure Choice
We implement a clean two-endpoint architecture focused purely on the domain logic:
1. **`POST /tickets/analyze`**: Chosen because creating/submitting a ticket implies modifying server state. We run the NLP engine synchronously since local heuristic matching takes <10ms. Returning the fully analyzed structure immediately removes the need for webhooks or polling.
2. **`GET /tickets`**: Fetches the descending timeline of logs. Useful for auditing and UI rendering.

### Classification Approach
We chose **Keyword-Based Deterministic Logic** driven by a configuration file (`rules.json`). 
**Why?**
Instead of black-box LLMs, this method guarantees 100% explainability. Support routing demands strict precision (i.e. if the user says "invoice", it **must** go to Billing). Rules are easily updatable by non-engineers via JSON, and they run entirely on CPU without any token costs or latency. Keyword sets deduplicate tokens intelligently to ensure the extraction array displays cleanly.

### Frontend Features
The React UI is robust, strictly following UX best-practices:
* **Interactive State Control**: Full `loading` overlay constraints preventing multiple submissions.
* **Error States**: Actively catches network errors and unpackages validation details. If you submit a blank or whitespace-only message, the `Pydantic 422 Error` is decoded and cleanly displayed.
* **Result Panel**: Displays Confidence (progress bar), Category, Priority Badges, Urgency Signals, and Extracted Keywords in an intuitive visual grid.
* **Latest-First History**: Ticket logs map directly in descending order alongside submissions.

### Testing
We enforce business logic continuity via Pytest coverage in `test_nlp.py`:
* **Classification Validation**: Asserts rules trigger proper text extraction.
* **Priority Logic**: Validates P1 through P3 mappings implicitly relying on context.
* **Urgency Detections**: Triggers proper signal cascades.
* **Bad Input Handling**: Ensures that empty spaces gracefully scale confidence down to `0.2` and drop to a sensible `Other` category.

---

## 🔒 Custom Rule Integration (The Twist)

**Rule: Security Vulnerabilities Escalation**
I implemented a specialized overriding sequence inside the NLP analyzer. If a ticket mentions severe security words (e.g., `"hack"`, `"vulnerability"`, `"breach"`):
1. The confidence score automatically locks at `0.99`.
2. The classification priority overrides any inherent baseline and forcibly escalates to **`P0`** immediately. 
*Rationale:* Time is critical during cyber incidents. A standard technical bug is P1; a security breach must notify highest-tier engineers instantly.

---

## 🔁 Final Reflection

**Why these design choices were made:**
I decided to treat the Analyzer as functionally independent from the backend model layer. Separating `nlp.py` from `routes.py` makes it incredibly easy to swap this heuristic framework for a transformer-based model (like spaCy or BERT) later. Furthermore, utilizing Pydantic's internal `@field_validator` ensures no corrupted data ever breaches the handler logic.

**What could be improved:**
The current confidence scale limits at `0.95` predictably, but adding stemming (e.g. converting `refunds` to `refund`) would make keyword matching drastically more resilient. Our setup allows single words; parsing bigrams (two-word phrases) would improve intent tracking. 

**Challenges faced:**
A key challenge was balancing the Confidence Score mathematics. Initially, an isolated urgency phrase might incorrectly skew a "Billing" ticket into appearing like a severe platform failure. I resolved this by re-weighting the logic: Categories now have higher multiplication factors (+0.15) over pure urgency (+0.1) unless intercepted by the Security Twist.

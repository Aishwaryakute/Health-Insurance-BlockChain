# Medical Insurance Blockchain (Python + Flask)

A minimal educational demo that simulates a *blockchain-style* ledger for medical insurance claims.
It features simple blocks, hashing, basic proof-of-work (configurable difficulty), and REST APIs to
register entities, submit claims, review (approve/reject) them, and mine blocks that record these actions.

> **Note**: This is a teaching prototype, **not** production-ready. No persistence, auth, encryption,
or real consensus/networking. Use for learning, demos, or assignments.

---

## ✅ Features
- In-memory blockchain with blocks, SHA-256 hashing, and simple Proof-of-Work.
- Entities: **patients**, **providers** (hospitals/clinics), **insurers**.
- Claim lifecycle: **submit → review (approve/reject) → mined to a block**.
- REST API using **Flask**.
- Deterministic IDs and simple validation.
- Easy to run on Windows/macOS/Linux.

---

## 🧰 Prerequisites
- Python 3.10+ recommended
- `pip`

---

## ⚙️ Setup & Run (Windows/macOS/Linux)

```bash
# 1) Create and activate a virtual environment (recommended)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Start the API server
python app.py
```

Server starts at: **http://127.0.0.1:5000**

---

## 🔗 API Endpoints (Quick Guide)

### Chain & Mining
- **GET** `/chain` → Full blockchain (blocks & pending transactions)
- **POST** `/mine` → Mine pending transactions into a new block
  - Body: `{ "miner": "insurer_id (optional for record)" }`

### Entities
- **POST** `/patient/register` → Register a new patient  
  Body: `{ "name": "Aisha", "dob": "2000-01-15" }`
- **POST** `/provider/register` → Register a new provider  
  Body: `{ "name": "City Hospital" }`
- **POST** `/insurer/register` → Register a new insurer  
  Body: `{ "name": "CareShield" }`
- **GET** `/entities` → List all entities

### Claims
- **POST** `/claim/submit` → Submit a claim  
  Body:
  ```json
  {
    "patient_id": "pat_1",
    "provider_id": "pro_1",
    "amount": 12000.0,
    "details": "MRI Scan and consultation",
    "diagnosis_code": "R51.9"
  }
  ```
- **POST** `/claim/review` → Approve/Reject a claim  
  Body:
  ```json
  {
    "claim_id": "clm_1",
    "insurer_id": "ins_1",
    "action": "approve"  # or "reject",
    "note": "Meets policy terms"
  }
  ```
- **GET** `/claims` → List all claims with status

---

## 🧪 Quick cURL Examples

```bash
# Register entities
curl -X POST http://127.0.0.1:5000/insurer/register -H "Content-Type: application/json" -d "{\"name\": \"CareShield\"}"
curl -X POST http://127.0.0.1:5000/provider/register -H "Content-Type: application/json" -d "{\"name\": \"City Hospital\"}"
curl -X POST http://127.0.0.1:5000/patient/register -H "Content-Type: application/json" -d "{\"name\": \"Aisha\", \"dob\": \"2000-01-15\"}"

# Submit claim
curl -X POST http://127.0.0.1:5000/claim/submit -H "Content-Type: application/json" -d "{\"patient_id\": \"pat_1\", \"provider_id\": \"pro_1\", \"amount\": 12000, \"details\": \"MRI Scan\", \"diagnosis_code\": \"R51.9\"}"

# Review claim
curl -X POST http://127.0.0.1:5000/claim/review -H "Content-Type: application/json" -d "{\"claim_id\": \"clm_1\", \"insurer_id\": \"ins_1\", \"action\": \"approve\", \"note\": \"OK\"}"

# Mine it into a block
curl -X POST http://127.0.0.1:5000/mine -H "Content-Type: application/json" -d "{\"miner\": \"ins_1\"}"

# View chain
curl http://127.0.0.1:5000/chain
```

---

## 🛡️ Educational Notes
- The **"blockchain"** here is a single-node ledger with Proof-of-Work (difficulty configurable in `blockchain.py`).
- There is **no persistence**: stopping the server will clear the in-memory data.
- Add persistence (e.g., SQLite/Postgres) and authentication if you want to evolve this into a real project.

---

## 📁 Project Structure

```
medical_insurance_blockchain/
├─ app.py
├─ blockchain.py
├─ models.py
├─ requirements.txt
└─ README.md
```

---

## 🧩 Ideas to Extend
- Add JWT auth and roles (patient/provider/insurer).
- Persist data in a DB; rehydrate chain on startup.
- Add QR code generation for claim verification endpoints.
- Add policy coverage rules and fraud heuristics.
- Add a simple React/HTML frontend calling these APIs.

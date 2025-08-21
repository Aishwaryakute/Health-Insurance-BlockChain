import json, hashlib, time
from typing import List, Dict, Optional
from models import Transaction, Block

class Blockchain:
    def __init__(self, difficulty: int = 3):
        self.chain: List[Block] = []
        self.pending: List[Transaction] = []
        self.difficulty = difficulty

        # Simple registries
        self.patients: Dict[str, Dict] = {}
        self.providers: Dict[str, Dict] = {}
        self.insurers: Dict[str, Dict] = {}

        # Claims store (not on-chain until mined as txs)
        self.claims: Dict[str, Dict] = {}

        # Create genesis block
        self._create_genesis()

    def _create_genesis(self):
        genesis = Block(
            index=0,
            timestamp=time.time(),
            transactions=[],
            previous_hash="0"*64,
            nonce=0,
            hash="",
        )
        genesis.hash = self._hash_block(genesis)
        self.chain.append(genesis)

    # --------------------------
    # Helpers
    # --------------------------
    def _hash_block(self, block: Block) -> str:
        block_copy = {
            "index": block.index,
            "timestamp": block.timestamp,
            "transactions": [t.__dict__ for t in block.transactions],
            "previous_hash": block.previous_hash,
            "nonce": block.nonce,
        }
        block_string = json.dumps(block_copy, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def _proof_of_work(self, block: Block) -> str:
        prefix = "0" * self.difficulty
        while True:
            h = self._hash_block(block)
            if h.startswith(prefix):
                return h
            block.nonce += 1

    def _new_block(self, transactions: List[Transaction]) -> Block:
        previous = self.chain[-1]
        block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            transactions=transactions,
            previous_hash=previous.hash,
            nonce=0,
            hash="",
        )
        block.hash = self._proof_of_work(block)
        self.chain.append(block)
        return block

    # --------------------------
    # Entity registration
    # --------------------------
    def _next_id(self, prefix: str, store: Dict[str, Dict]) -> str:
        return f"{prefix}_{len(store) + 1}"

    def register_patient(self, name: str, dob: str) -> Dict:
        pid = self._next_id("pat", self.patients)
        self.patients[pid] = {"id": pid, "name": name, "dob": dob}
        self.pending.append(Transaction("register", {"entity": "patient", "id": pid}))
        return self.patients[pid]

    def register_provider(self, name: str) -> Dict:
        prid = self._next_id("pro", self.providers)
        self.providers[prid] = {"id": prid, "name": name}
        self.pending.append(Transaction("register", {"entity": "provider", "id": prid}))
        return self.providers[prid]

    def register_insurer(self, name: str) -> Dict:
        iid = self._next_id("ins", self.insurers)
        self.insurers[iid] = {"id": iid, "name": name}
        self.pending.append(Transaction("register", {"entity": "insurer", "id": iid}))
        return self.insurers[iid]

    # --------------------------
    # Claims
    # --------------------------
    def submit_claim(self, patient_id: str, provider_id: str, amount: float, details: str, diagnosis_code: str) -> Dict:
        assert patient_id in self.patients, "Invalid patient_id"
        assert provider_id in self.providers, "Invalid provider_id"
        cid = self._next_id("clm", self.claims)
        claim = {
            "id": cid,
            "patient_id": patient_id,
            "provider_id": provider_id,
            "amount": float(amount),
            "details": details,
            "diagnosis_code": diagnosis_code,
            "status": "submitted",
            "history": [],
            "created_at": time.time(),
        }
        self.claims[cid] = claim
        self.pending.append(Transaction("claim_submit", {"claim_id": cid, "amount": amount}))
        return claim

    def review_claim(self, claim_id: str, insurer_id: str, action: str, note: str = "") -> Dict:
        assert insurer_id in self.insurers, "Invalid insurer_id"
        assert claim_id in self.claims, "Invalid claim_id"
        assert action in ("approve", "reject"), "Action must be 'approve' or 'reject'"
        claim = self.claims[claim_id]
        claim["status"] = "approved" if action == "approve" else "rejected"
        claim["history"].append({
            "action": action,
            "insurer_id": insurer_id,
            "note": note,
            "timestamp": time.time()
        })
        self.pending.append(Transaction("claim_review", {"claim_id": claim_id, "action": action, "insurer_id": insurer_id}))
        return claim

    # --------------------------
    # Mining
    # --------------------------
    def mine(self, miner: Optional[str] = None) -> Dict:
        if not self.pending:
            return {"message": "No pending transactions"}
        # Optional: reward miner (record only; no currency here)
        if miner:
            self.pending.append(Transaction("mine_reward", {"to": miner, "note": "Block mined"}))
        block = self._new_block(self.pending.copy())
        self.pending.clear()
        return {"message": "Block mined", "block": block.to_dict()}

    # --------------------------
    # Export helpers
    # --------------------------
    def to_dict(self) -> Dict:
        return {
            "length": len(self.chain),
            "chain": [b.to_dict() for b in self.chain],
            "pending": [t.__dict__ for t in self.pending],
        }

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional
from time import time

@dataclass
class Transaction:
    type: str  # 'register' | 'claim_submit' | 'claim_review' | 'mine_reward'
    payload: Dict
    timestamp: float = field(default_factory=time)

@dataclass
class Block:
    index: int
    timestamp: float
    transactions: List[Transaction]
    previous_hash: str
    nonce: int = 0
    hash: str = ""

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": [asdict(t) for t in self.transactions],
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash,
        }

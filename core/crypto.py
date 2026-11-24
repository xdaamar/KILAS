import hmac
from core.config import LABS_BY_ID, hash_flag

def verify_flag(lab_id: str, submitted_flag: str) -> bool:
    """
    Verifies a user-submitted flag against the salted cryptographic hash.
    Uses constant-time comparison to prevent timing side-channel attacks.
    """
    if not submitted_flag or not isinstance(submitted_flag, str):
        return False
        
    lab = LABS_BY_ID.get(lab_id)
    if not lab:
        return False
        
    submitted_cleaned = submitted_flag.strip()
    submitted_hash = hash_flag(submitted_cleaned)
    expected_hash = lab["flag_hash"]
    
    return hmac.compare_digest(submitted_hash, expected_hash)

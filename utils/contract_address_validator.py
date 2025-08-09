# -*- coding: utf-8 -*-
"""
📦 ماژول: contract_address_validator.py
🎯 هدف: اعتبارسنجی آدرس کانترکت/مینت برای شبکه‌های مختلف (Solana, EVM)
- Solana: بررسی Base58 و طول 32 بایت (PublicKey / Mint)
- EVM (Ethereum-compatible): بررسی 0x + 40 هگز + (در صورت موجود بودن Keccak) چک‌سام EIP-55

🛠 بدون وابستگی خارجی کار می‌کند.
   اگر ماژول‌های keccak/sha3 در سیستم موجود باشند، صحت چک‌سام EIP-55 هم محاسبه می‌شود.

👤 نویسنده: MimAT
"""

from dataclasses import dataclass
from typing import Optional, Literal

Chain = Literal["solana", "evm"]

# -----------------------------
# ابزارهای Base58 (بدون کتابخانه خارجی)
# -----------------------------
_BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_BASE58_MAP = {c: i for i, c in enumerate(_BASE58_ALPHABET)}

def b58decode(s: str) -> bytes:
    """Decode Base58 string to bytes. Raises ValueError on invalid char."""
    if not s:
        return b""
    num = 0
    for ch in s:
        try:
            num = num * 58 + _BASE58_MAP[ch]
        except KeyError:
            raise ValueError(f"Invalid Base58 character: {repr(ch)}")
    # Convert number to bytes
    # Count leading zeros:
    pad = 0
    for ch in s:
        if ch == '1':
            pad += 1
        else:
            break
    # number to bytes
    out = bytearray()
    while num > 0:
        num, rem = divmod(num, 256)
        out.append(rem)
    out = bytes(reversed(out))
    return b"\x00" * pad + out

# -----------------------------
# EIP-55 Keccak (اختیاری)
# -----------------------------
def _keccak_256(data: bytes) -> Optional[bytes]:
    """
    Returns keccak256(data) if a keccak provider is available, otherwise None.
    Tries: pysha3 (sha3), Crypto.Hash.keccak, eth_utils
    """
    # pysha3 (most common)
    try:
        import sha3  # type: ignore
        k = sha3.keccak_256()
        k.update(data)
        return k.digest()
    except Exception:
        pass

    # Crypto.Hash.keccak (pycryptodome)
    try:
        from Crypto.Hash import keccak  # type: ignore
        k = keccak.new(digest_bits=256)
        k.update(data)
        return k.digest()
    except Exception:
        pass

    # eth_utils (returns hex str); we can adapt
    try:
        from eth_utils import keccak as eth_keccak  # type: ignore
        return bytes(eth_keccak(data))
    except Exception:
        pass

    return None

def _to_checksum_address(lower_hex: str) -> Optional[str]:
    """
    Build EIP-55 checksum from a lowercased hex address (no 0x).
    Returns checksummed '0x...' or None if keccak isn't available.
    """
    if len(lower_hex) != 40 or any(c not in "0123456789abcdef" for c in lower_hex):
        return None
    h = _keccak_256(lower_hex.encode("ascii"))
    if h is None:
        return None
    hash_hex = h.hex()
    result = []
    for i, ch in enumerate(lower_hex):
        if ch.isalpha():
            # If top nibble of hash at position i is >= 8, uppercase
            if int(hash_hex[i], 16) >= 8:
                result.append(ch.upper())
            else:
                result.append(ch)
        else:
            result.append(ch)
    return "0x" + "".join(result)

def _is_eip55_checksum_valid(addr: str) -> Optional[bool]:
    """
    Check EIP-55 checksum validity for a given '0x...' address.
    Returns:
      True  -> checksum valid
      False -> checksum invalid
      None  -> checksum not checked (no keccak available)
    """
    if not addr.startswith("0x") or len(addr) != 42:
        return False
    body = addr[2:]
    lower = body.lower()
    checksummed = _to_checksum_address(lower)
    if checksummed is None:
        return None
    return (checksummed == addr)

# -----------------------------
# نتایج و خطاها
# -----------------------------
@dataclass
class ValidationResult:
    is_valid: bool
    chain: Optional[Chain]
    normalized: Optional[str]
    checksum_ok: Optional[bool]  # برای EVM: True/False/None
    reason: Optional[str]

# -----------------------------
# حدس شبکه از روی الگو
# -----------------------------
def guess_chain_by_address(address: str) -> Optional[Chain]:
    a = address.strip()
    if a.startswith("0x") and len(a) == 42:
        # evm-like
        return "evm"
    # Solana pattern: Base58, variable length ~32 bytes → usually 43-44 chars, but we decode to confirm
    # Quick heuristic: consists only of Base58 characters and length in a plausible range
    if 32 <= len(a) <= 64 and all(ch in _BASE58_ALPHABET for ch in a):
        return "solana"
    return None

# -----------------------------
# اعتبارسنجی Solana
# -----------------------------
def validate_solana_address(address: str) -> ValidationResult:
    a = address.strip()
    if not a:
        return ValidationResult(False, "solana", None, None, "آدرس خالی است.")
    # فقط کاراکترهای Base58 مجاز
    for ch in a:
        if ch not in _BASE58_ALPHABET:
            return ValidationResult(False, "solana", None, None, f"کاراکتر نامعتبر در Base58: {repr(ch)}")
    try:
        raw = b58decode(a)
    except ValueError as e:
        return ValidationResult(False, "solana", None, None, f"Base58 نامعتبر: {e}")
    if len(raw) != 32:
        return ValidationResult(False, "solana", None, None, f"طول کلید باید 32 بایت باشد، طول فعلی: {len(raw)}")
    if raw == b"\x00" * 32:
        return ValidationResult(False, "solana", None, None, "کلید نمی‌تواند تماماً صفر باشد.")
    # نکته: صحت روی منحنی Ed25519 را اینجا بررسی نمی‌کنیم (نیازمند کتابخانه/ RPC)
    return ValidationResult(True, "solana", a, None, None)

# -----------------------------
# اعتبارسنجی EVM
# -----------------------------
def validate_evm_address(address: str) -> ValidationResult:
    a = address.strip()
    if not a.startswith("0x"):
        return ValidationResult(False, "evm", None, None, "باید با 0x شروع شود.")
    if len(a) != 42:
        return ValidationResult(False, "evm", None, None, f"طول آدرس باید 42 کاراکتر باشد، طول فعلی: {len(a)}")
    body = a[2:]
    if any(c not in "0123456789abcdefABCDEF" for c in body):
        return ValidationResult(False, "evm", None, None, "کاراکتر نامعتبر (باید هگزادسیمال باشد).")

    # اگر همه حروف کوچک یا همه بزرگ باشند، طبق EIP-55 می‌تواند بدون چک‌سام هم معتبر تلقی شود.
    if body.islower() or body.isupper():
        # تلاش برای ساخت نسخه checksum و بازگرداندن آن به عنوان normalized
        checksummed = _to_checksum_address(body.lower())
        if checksummed is None:
            # keccak در دسترس نیست؛ آدرس را lowercase نرمالایز می‌کنیم
            return ValidationResult(True, "evm", "0x" + body.lower(), None, None)
        else:
            return ValidationResult(True, "evm", checksummed, True, None)

    # در غیر اینصورت، حتماً باید چک‌سام معتبر باشد
    checksum_ok = _is_eip55_checksum_valid(a)
    if checksum_ok is None:
        # keccak در دسترس نیست؛ در نبود امکان بررسی، قبول نمی‌کنیم تا خطای سایلنت نداشته باشیم
        return ValidationResult(False, "evm", None, None, "عدم دسترسی به Keccak برای بررسی چک‌سام EIP-55.")
    if not checksum_ok:
        return ValidationResult(False, "evm", None, False, "چک‌سام EIP-55 نامعتبر است.")
    return ValidationResult(True, "evm", a, True, None)

# -----------------------------
# اینترفیس اصلی
# -----------------------------
def validate_address(address: str, chain_hint: Optional[Chain] = None) -> ValidationResult:
    """
    ✅ استفاده اصلی:
        res = validate_address(addr)              # حدس شبکه + اعتبارسنجی
        res = validate_address(addr, "solana")    # اجباراً سولانا
        res = validate_address(addr, "evm")       # اجباراً EVM

    🧾 خروجی:
        ValidationResult(
            is_valid: bool,
            chain: "solana" | "evm" | None,
            normalized: Optional[str],   # برای EVM ممکن است آدرس چک‌سام‌دار برگردانده شود
            checksum_ok: Optional[bool], # فقط برای EVM معنی دارد
            reason: Optional[str],       # در صورت نامعتبر بودن
        )
    """
    if not address or not address.strip():
        return ValidationResult(False, None, None, None, "آدرس خالی است.")

    if chain_hint is None:
        chain = guess_chain_by_address(address)
    else:
        chain = chain_hint

    if chain == "solana":
        return validate_solana_address(address)
    elif chain == "evm":
        return validate_evm_address(address)
    else:
        # تلاش: ابتدا به عنوان EVM، سپس Solana
        evm_try = validate_evm_address(address)
        if evm_try.is_valid:
            return evm_try
        sol_try = validate_solana_address(address)
        if sol_try.is_valid:
            return sol_try
        # هر دو نامعتبر
        # دلیل دقیق‌تر را برگردانیم (اولویت با chain حدسی)
        reason = evm_try.reason or sol_try.reason or "الگوی آدرس با شبکه‌های پشتیبانی‌شده سازگار نیست."
        return ValidationResult(False, None, None, None, reason)

# -----------------------------
# اجرای مستقیم برای تست سریع
# -----------------------------
if __name__ == "__main__":
    samples = [
        # EVM
        "0x0000000000000000000000000000000000000000",  # معتبر (بدون چک‌سام) ولی آدرس صفر (کاربردی نیست)
        "0x52908400098527886E0F7030069857D2E4169EE7",  # نمونه EIP-55 معتبر (از EIP-55)
        "0x52908400098527886e0f7030069857d2e4169ee7",  # همین آدرس ولی lowercase (بدون چک‌سام)
        "0x52908400098527886E0F7030069857D2E4169EE8",  # چک‌سام اشتباه

        # Solana (نمونه‌های ساختگی/واقعی باید 32 بایت Base58 باشند)
        "11111111111111111111111111111111",            # خیلی کوتاه (نامعتبر برای 32 بایت)
        "So11111111111111111111111111111111111111112", # طول و Base58 خوب، ولی تست کنید
    ]
    for s in samples:
        out = validate_address(s)
        print(s, "=>", out)

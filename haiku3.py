#!/usr/bin/env python3
import argparse, json, os, sys, random, time, base64, hmac, hashlib
from dataclasses import dataclass, asdict
from typing import List, Tuple, Optional

# Optional Ed25519 (PyNaCl). If missing, we use HMAC-SHA256 symmetric signing.
ED25519_AVAILABLE = False
try:
    from nacl.signing import SigningKey, VerifyKey
    ED25519_AVAILABLE = True
except Exception:
    # Create dummy classes when nacl is not available
    class SigningKey: pass
    class VerifyKey: pass

# ----------------------- 3-adic utilities -----------------------

def stamp_to_int(digits: List[int]) -> int:
    v = 0
    p = 1
    for a in digits:
        v += a * p
        p *= 3
    return v

def int_to_stamp(value: int, depth: int) -> List[int]:
    out = []
    x = value
    for _ in range(depth):
        out.append(x % 3)
        x //= 3
    return out

def flip_deep_digit(stamp: List[int], k: int, delta: int) -> List[int]:
    assert 0 <= k < len(stamp)
    out = stamp[:]
    out[k] = (out[k] + delta) % 3
    return out

def delta_k(prev: List[int], curr: List[int]) -> Optional[Tuple[int,int]]:
    """Return (k, delta) if curr = prev + delta*3^k in Z_3 (digitwise mod 3) with single differing k; else None."""
    if len(prev) != len(curr): return None
    ks = [i for i,(a,b) in enumerate(zip(prev,curr)) if a!=b]
    if len(ks)!=1: return None
    k = ks[0]
    a,b = prev[k], curr[k]
    # delta in {+1,-1} mod 3: a->b
    if (a+1)%3 == b: d=+1
    elif (a-1)%3 == b: d=-1
    else: return None
    return (k,d)

# ----------------------- Signing backends -----------------------

class Signer:
    def sign(self, msg: bytes) -> bytes: ...
    def public(self) -> str: ...
    def kind(self) -> str: ...

class HMACSigner(Signer):
    def __init__(self, key: bytes):
        self.key = key
    def sign(self, msg: bytes) -> bytes:
        return hmac.new(self.key, msg, hashlib.sha256).digest()
    def public(self) -> str:
        # publish only a commitment to the key (so verifiers who share the secret can check)
        return "hmac-sha256:"+base64.urlsafe_b64encode(hashlib.sha256(self.key).digest()).decode().rstrip("=")
    def kind(self) -> str: return "hmac-sha256"

class Ed25519Signer(Signer):
    def __init__(self, sk: SigningKey):
        self.sk = sk
        self.vk = sk.verify_key
    def sign(self, msg: bytes) -> bytes:
        return self.sk.sign(msg).signature
    def public(self) -> str:
        return "ed25519:"+base64.urlsafe_b64encode(bytes(self.vk)).decode().rstrip("=")
    def kind(self) -> str: return "ed25519"

def load_signer(path: str) -> Signer:
    with open(path,"rb") as f:
        data = f.read()
    meta = json.loads(data.decode())
    kind = meta["kind"]
    if kind=="ed25519":
        if not ED25519_AVAILABLE:
            raise RuntimeError("PyNaCl not installed; cannot load ed25519 key.")
        sk = SigningKey(base64.urlsafe_b64decode(meta["secret"]+"==="))
        return Ed25519Signer(sk)
    elif kind=="hmac-sha256":
        key = base64.urlsafe_b64decode(meta["secret"]+"===")
        return HMACSigner(key)
    else:
        raise RuntimeError("Unknown key kind")

def create_key(path: str, kind: str):
    if os.path.exists(path):
        raise RuntimeError(f"Key file exists: {path}")
    if kind=="ed25519":
        if not ED25519_AVAILABLE:
            raise RuntimeError("PyNaCl not installed. Use --kind hmac or install PyNaCl.")
        sk = SigningKey.generate()
        secret = base64.urlsafe_b64encode(bytes(sk)).decode().rstrip("=")
        meta = {"kind":"ed25519","secret":secret}
    elif kind=="hmac":
        secret = os.urandom(32)
        meta = {"kind":"hmac-sha256","secret":base64.urlsafe_b64encode(secret).decode().rstrip("=")}
    else:
        raise RuntimeError("kind must be 'ed25519' or 'hmac'")
    with open(path,"wb") as f:
        f.write(json.dumps(meta).encode())
    print(f"Created key: {path}")

# ----------------------- Data model -----------------------

@dataclass
class HaikuState:
    depth: int
    k_min: int
    lines: List[str]
    stamps: List[List[int]]  # three stamps
    time: float
    signer_pub: Optional[str]=None

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    @staticmethod
    def from_json(s: str) -> "HaikuState":
        obj = json.loads(s)
        return HaikuState(**obj)

def save_state(path: str, state: HaikuState):
    with open(path,"w") as f:
        f.write(state.to_json())

def load_state(path: str) -> HaikuState:
    with open(path,"r") as f:
        return HaikuState.from_json(f.read())

def fmt_stamp(s: List[int]) -> str:
    return "⟦" + " ".join(str(x) for x in s) + "⟧₃"

# ----------------------- Core operations -----------------------

def init_state(path:str, depth:int, kmin:int, lines:List[str], stamps_opt:Optional[List[str]], signer_pub:Optional[str]):
    if len(lines)!=3: raise RuntimeError("Provide exactly 3 lines.")
    if stamps_opt:
        stamps=[]
        for t in stamps_opt:
            digits=[int(x) for x in t.replace(",", " ").split()]
            if len(digits)!=depth: raise RuntimeError("Stamp length mismatch with depth.")
            if any(d not in (0,1,2) for d in digits): raise RuntimeError("Digits must be 0,1,2.")
            stamps.append(digits)
    else:
        # random stamps
        stamps=[[random.randint(0,2) for _ in range(depth)] for __ in range(3)]
    st=HaikuState(depth=depth,k_min=kmin,lines=lines,stamps=stamps,time=time.time(),signer_pub=signer_pub)
    save_state(path,st)
    print_state(st)

def print_state(st: HaikuState, header:str=""):
    if header: print(header)
    print("Haiku:")
    for i,(line,stamp) in enumerate(zip(st.lines, st.stamps), start=1):
        print(f"  L{i}: {line}")
        print(f"      Stamp {fmt_stamp(stamp)} (int {stamp_to_int(stamp)})")
    if st.signer_pub:
        print(f"Signer pub: {st.signer_pub}")
    print(f"depth={st.depth}, k_min={st.k_min}")

def gen_successor(prev: HaikuState, lines: Optional[List[str]], fixed_k: Optional[int], same_k: bool) -> Tuple[HaikuState, List[Tuple[int,int]]]:
    depth=prev.depth
    kmin=prev.k_min
    if lines is None: lines = prev.lines
    if len(lines)!=3: raise RuntimeError("Need exactly 3 lines.")
    deltas=[]
    ks=[]
    new_stamps=[]
    for i,stamp in enumerate(prev.stamps):
        if fixed_k is None:
            k = random.randint(max(kmin,0), depth-1)
        else:
            k = fixed_k
            if k < kmin or k >= depth: raise RuntimeError("fixed_k out of range")
        delta = random.choice([-1,1])
        ks.append(k)
        deltas.append((k,delta))
        new_stamps.append(flip_deep_digit(stamp,k,delta))
    if same_k and not all(k==ks[0] for k in ks):
        # retry with same k
        k=ks[0]
        new_stamps=[]
        deltas=[]
        for stamp in prev.stamps:
            delta = random.choice([-1,1])
            deltas.append((k,delta))
            new_stamps.append(flip_deep_digit(stamp,k,delta))
    st=HaikuState(depth=depth,k_min=kmin,lines=lines,stamps=new_stamps,time=time.time(),signer_pub=prev.signer_pub)
    return st, deltas

def verify_continuity(prev: HaikuState, curr: HaikuState, same_k_required: bool=False) -> Tuple[bool,str]:
    if prev.depth!=curr.depth or prev.k_min!=curr.k_min:
        return False,"depth/k_min mismatch"
    ks=[]
    for i,(a,b) in enumerate(zip(prev.stamps, curr.stamps)):
        res = delta_k(a,b)
        if res is None: return False, f"L{i+1} not a single ±1 flip in one digit"
        k, d = res
        if k < prev.k_min: return False, f"L{i+1} k={k} < k_min"
        ks.append(k)
    if same_k_required and not all(k==ks[0] for k in ks):
        return False, "Not the same k across all lines"
    return True, "OK"

# ----------------------- DID-ish handshake -----------------------

def make_commitment(st: HaikuState, keyfile: Optional[str], note:str, nonce: str) -> dict:
    sig_b64 = ""
    kind = "none"
    signer_pub = st.signer_pub or ""
    
    if keyfile:
        signer = load_signer(keyfile)
        signer_pub = signer.public()
        kind = signer.kind()
    
    payload = {
        "lines": st.lines,
        "stamps": st.stamps,
        "depth": st.depth,
        "k_min": st.k_min,
        "note": note,
        "nonce": nonce,
        "time": st.time,
        "signer_pub": signer_pub
    }
    
    if keyfile:
        msg = json.dumps(payload, separators=(",",":")).encode()
        sig = signer.sign(msg)
        sig_b64 = base64.urlsafe_b64encode(sig).decode().rstrip("=")
    
    return {"payload": payload, "sig": sig_b64, "sig_kind": kind}

def verify_signature(commitment: dict, keyfile_or_pub: Optional[str]) -> bool:
    payload = commitment["payload"]
    msg = json.dumps(payload, separators=(",",":")).encode()
    sig = base64.urlsafe_b64decode(commitment["sig"]+"===") if commitment["sig"] else b""
    kind = commitment.get("sig_kind","none")
    if kind=="none": return True  # nothing to check
    if kind=="hmac-sha256":
        # verifier must share the same secret key file
        if not keyfile_or_pub: return False
        signer = load_signer(keyfile_or_pub)
        expect = signer.sign(msg)
        return hmac.compare_digest(expect, sig)
    if kind=="ed25519":
        if not ED25519_AVAILABLE: return False
        if not keyfile_or_pub: return False
        if keyfile_or_pub.endswith(".json"):
            # allow loading local key to get pub
            signer = load_signer(keyfile_or_pub)
            pub = signer.public().split(":",1)[1]
            vk = VerifyKey(base64.urlsafe_b64decode(pub+"==="))
        else:
            pub = keyfile_or_pub.split(":",1)[1] if ":" in keyfile_or_pub else keyfile_or_pub
            vk = VerifyKey(base64.urlsafe_b64decode(pub+"==="))
        try:
            vk.verify(msg, sig)
            return True
        except Exception:
            return False
    return False

# ----------------------- CLI -----------------------

def main():
    p = argparse.ArgumentParser(description="3-adic Successor-Haiku CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    kgen = sub.add_parser("keygen"); kgen.add_argument("--out", required=True); kgen.add_argument("--kind", choices=["ed25519","hmac"], default="hmac")

    initp = sub.add_parser("init")
    initp.add_argument("--out", required=True)
    initp.add_argument("--depth", type=int, default=6)
    initp.add_argument("--kmin", type=int, default=4)
    initp.add_argument("--line", action="append", required=True, help="Provide exactly 3 times")
    initp.add_argument("--stamp", action="append", help="Optional: 3 lines of digits like '1 0 2 2 0 1'")
    initp.add_argument("--pub", help="Optional: signer public")

    showp = sub.add_parser("show"); showp.add_argument("--state", required=True)

    nextp = sub.add_parser("next")
    nextp.add_argument("--prev", required=True)
    nextp.add_argument("--out", required=True)
    nextp.add_argument("--line", action="append", help="Provide exactly 3 to change text; else reuse")
    nextp.add_argument("--k", type=int, help="Fix k for all lines")
    nextp.add_argument("--same-k", action="store_true", help="Enforce same k across all lines")

    ver = sub.add_parser("verify")
    ver.add_argument("--prev", required=True)
    ver.add_argument("--curr", required=True)
    ver.add_argument("--same-k", action="store_true")

    commit = sub.add_parser("commit")
    commit.add_argument("--state", required=True)
    commit.add_argument("--key", help="signing key (json) or omit")
    commit.add_argument("--nonce", required=True)
    commit.add_argument("--note", default="")

    check = sub.add_parser("check")
    check.add_argument("--prev", required=True)
    check.add_argument("--curr", required=True)
    check.add_argument("--same-k", action="store_true")
    check.add_argument("--commit", required=True, help="commitment JSON file from 'commit'")
    check.add_argument("--key-or-pub", help="key file (HMAC) or ed25519 pub string")

    args = p.parse_args()

    if args.cmd=="keygen":
        create_key(args.out, args.kind); return

    if args.cmd=="init":
        if args.stamp and len(args.stamp)!=3: sys.exit("Provide exactly 3 --stamp lines or none")
        init_state(args.out, args.depth, args.kmin, args.line, args.stamp, args.pub); return

    if args.cmd=="show":
        st=load_state(args.state); print_state(st); return

    if args.cmd=="next":
        prev=load_state(args.prev)
        lines=args.line if args.line else None
        curr, deltas = gen_successor(prev, lines, args.k, args.same_k)
        save_state(args.out, curr)
        print_state(curr, header="Successor created")
        print("Deltas (k,±1):", deltas)
        ok,msg = verify_continuity(prev,curr,same_k_required=args.same_k)
        print("Continuity:", msg if ok else "FAIL: "+msg)
        return

    if args.cmd=="verify":
        prev=load_state(args.prev); curr=load_state(args.curr)
        ok,msg=verify_continuity(prev,curr,same_k_required=args.same_k)
        print("OK" if ok else f"FAIL: {msg}")
        return

    if args.cmd=="commit":
        st=load_state(args.state)
        c = make_commitment(st, args.key, args.note, args.nonce)
        print(json.dumps(c, indent=2)); return

    if args.cmd=="check":
        prev=load_state(args.prev); curr=load_state(args.curr)
        ok,msg=verify_continuity(prev,curr,same_k_required=args.same_k)
        if not ok:
            print(f"Continuity FAIL: {msg}"); sys.exit(1)
        with open(args.commit,"r") as f: c=json.load(f)
        sig_ok = verify_signature(c, args.key_or_pub)
        print("Continuity: OK")
        print("Signature : " + ("OK" if sig_ok else "FAIL"))
        return

if __name__=="__main__":
    main()
# /// script
# requires-python = ">=3.13"
# dependencies = ["cryptography>=46", "cbor2>=5.7", "PyNaCl>=1.6"]
# ///
"""Independent deterministic fixtures. Inputs are public, synthetic test values."""
from base64 import urlsafe_b64encode
from hashlib import sha256
from pathlib import Path
import json
import sys

from cbor2 import dumps
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from nacl.bindings import crypto_aead_xchacha20poly1305_ietf_encrypt

def cbor(x):
    return dumps(x, canonical=True)

def digest(x):
    return sha256(x).digest()

def encode(x):
    return urlsafe_b64encode(x).rstrip(b"=").decode()

P = "https://identity.example"
suite = "QUiDDANCE-V1"
secret = bytes(range(32))
signer = Ed25519PrivateKey.from_private_bytes(bytes(range(32,64)))
recovery = Ed25519PrivateKey.from_private_bytes(HKDF(
    algorithm=hashes.SHA256(), length=32, salt=digest(P.encode()),
    info=b"QUiDDANCE-V1/recovery/sign").derive(secret))
kem = X25519PrivateKey.from_private_bytes(bytes(range(64,96))).public_key().public_bytes_raw()
other = X25519PrivateKey.from_private_bytes(bytes(range(96,128))).public_key().public_bytes_raw()
target = digest(b"device")
z = bytes(32)
fields = [1, suite, P, "create", z, z, 1, z, target,
          signer.public_key().public_bytes_raw(), kem, 7,
          recovery.public_key().public_bytes_raw(), other, 1]

def record(event):
    b = cbor(event)
    return cbor([b, signer.sign(b)])

genesis = record(fields)
identity = digest(genesis)
proof = cbor([1,suite,P,"register",identity,target,secret,identity])
# This independent kit vector tests encoding and signing derivation separately.
# The genesis fixture uses independent syntactic recipient keys.
payload = cbor([1,suite,P,identity,1,secret])
cursor = cbor([1,suite,P,"resolve",identity,target,secret,digest(cbor([1,identity]))])
sid = digest(b"synthetic pairing session")
expires = 2110000120
join = cbor([1, suite, P, "pair-join", sid, expires, target, fields[9], kem])
qr = cbor([1, suite, P, "pair-qr", sid, expires, target, fields[9], kem, secret])
fixture = {
    "pair_session":encode(sid), "pair_expires":expires,
    "pair_offer":encode(cbor([join,signer.sign(join)])), "pair_qr":encode(qr),
    "provider":P, "genesis":encode(genesis), "principal":encode(identity),
    "cursor":encode(cursor), "cursor_signature":encode(signer.sign(cursor)),
    "proof":encode(proof), "signature":encode(signer.sign(proof)),
    "kit":encode(payload+digest(payload)), "recovery_sign":encode(fields[12]),
    "xchacha":encode(crypto_aead_xchacha20poly1305_ietf_encrypt(
        b"synthetic", b"context", bytes(range(24)), secret)),
    "invalid":[encode(b) for b in [
        genesis+b"\0", genesis[:-1], b"\x98\x02"+genesis[1:],
        record([2]+fields[1:]),record([1,"other"]+fields[2:]),
        record(fields+[0]),record(fields[:10]+[z]+fields[11:])]]
}
path = Path(__file__).parent / "fixtures/v1.json"
if sys.argv[1:] == ["--write"]:
    path.write_text(json.dumps(fixture,indent=2)+"\n")
elif json.loads(path.read_text()) != fixture:
    raise SystemExit("V1 vector mismatch")
else:
    print("Independent CBOR, Ed25519, HKDF, XChaCha and malformed vectors match")

# Independent preview vectors for the CBOR context, scalar mapping and role identities.
# The input bytes here are synthetic, including both private inputs.
from cryptography.hazmat.primitives.asymmetric import ec
profile = "Tessera-pair-1/SPAKE2-P256-SHA256-HKDF-HMAC"
guest = [
    digest(b"guest"),
    Ed25519PrivateKey.from_private_bytes(bytes(range(128,160))).public_key().public_bytes_raw(),
    X25519PrivateKey.from_private_bytes(bytes(range(160,192))).public_key().public_bytes_raw(),
]
enrollment = record([1,suite,P,"enroll",identity,identity,2,target,*guest,4,*fields[12:]])
pair = {"event":encode(enrollment)}
for name, mode, value, suffix in (
    ("desktop", "desktop", b"00012345", []),
    ("qr", "qr", secret, []),
    ("retry", "desktop", b"00012345", [1]),
):
    context = cbor([1,suite,P,profile,mode,sid,expires,*fields[8:11],*guest,4,*suffix])
    wide = HKDF(algorithm=hashes.SHA256(), length=64, salt=digest(context),
                info=b"QUiDDANCE-V1/pair/w").derive(value)
    w = int.from_bytes(wide,"big") % ec.SECP256R1().group_order
    assert w != 0
    pair[name] = {"context":encode(digest(context)), "w":encode(w.to_bytes(32,"big")),
                  "a":encode(cbor(["A",context])), "b":encode(cbor(["B",context]))}
pair_path = Path(__file__).parent / "fixtures/enrollment.json"
if sys.argv[1:] == ["--write"]:
    pair_path.write_text(json.dumps(pair,indent=2)+"\n")
elif json.loads(pair_path.read_text()) != pair:
    raise SystemExit("Pairing preview vector mismatch")
else:
    print("Independent pairing contexts, scalars, identities and signed enrollment match")

from pathlib import Path
from cryptography.hazmat.primitives import serialization as s
from cryptography.hazmat.primitives.asymmetric import rsa
import sys


folder = Path.home() / ".dbt"
folder.mkdir(exist_ok=True)
path = folder / (sys.argv[1] if len(sys.argv) > 1 else "rsa_key.p8")
if path.exists():
    raise SystemExit(f"Đã có {path}, không ghi đè")

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
path.write_bytes(key.private_bytes(
    s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()))
public = key.public_key().public_bytes(
    s.Encoding.PEM, s.PublicFormat.SubjectPublicKeyInfo).decode()
print("".join(public.strip().splitlines()[1:-1]))
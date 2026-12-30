import argparse
from pathlib import Path

import boto3

parser = argparse.ArgumentParser()
parser.add_argument("--bucket", required=True)
parser.add_argument("--root", type=Path, default=Path("data/bronze"))
args = parser.parse_args()

client = boto3.client("s3")
files = sorted(args.root.rglob("*.parquet"))
if not files:
    raise SystemExit(f"Không có file Parquet trong {args.root}")

for path in files:
    key = f"bronze/{path.relative_to(args.root).as_posix()}"
    client.upload_file(str(path), args.bucket, key)
    print("Đã upload", key)

print(f"Tổng: {len(files)} file")
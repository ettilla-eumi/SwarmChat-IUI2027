"""Verify the distributed evaluation and reproduction file manifests."""
from pathlib import Path
from hashlib import sha256

base=Path(__file__).resolve().parent
for folder in (base,base.parent/'evaluation'):
    lines=(folder/'SHA256SUMS.txt').read_text().splitlines()
    for line in lines:
        expected,name=line.split('  ',1)
        path=folder/name
        if sha256(path.read_bytes()).hexdigest()!=expected:
            raise SystemExit(f'Checksum mismatch: {name}')
    print(f'{folder.name}: {len(lines)} files verified')

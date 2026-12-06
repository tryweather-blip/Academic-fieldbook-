"""Fetch the exact licensed data inputs needed by build_bible_data.py."""
from pathlib import Path
import json,urllib.request,hashlib,concurrent.futures
root=Path(__file__).resolve().parents[1]
def fetch(item):
 path=root/item['local'];path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists()and hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']:return
 data=urllib.request.urlopen(item['url'],timeout=120).read()
 if hashlib.sha256(data).hexdigest()!=item['sha256']:raise ValueError('Checksum mismatch: '+item['path'])
 path.write_bytes(data)
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as p:list(p.map(fetch,json.loads((root/'sources.lock.json').read_text())['files']))
print('Pinned source data available; run python scripts/build_bible_data.py')

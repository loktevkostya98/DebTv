#!/bin/bash
# Официальный deb IPTVnator с GitHub. Плеер, не список каналов.
set -euo pipefail
url=$(python3 - << 'PY'
import json
import urllib.request
req = urllib.request.Request(
    "https://api.github.com/repos/4gray/iptvnator/releases/latest",
    headers={"User-Agent": "DebTv"},
)
with urllib.request.urlopen(req, timeout=40) as resp:
    rel = json.load(resp)
for asset in rel.get("assets", []):
    name = asset.get("name", "")
    if name.endswith("linux-amd64.deb") or name.endswith("amd64.deb"):
        print(asset["browser_download_url"])
        break
else:
    raise SystemExit("В релизе IPTVnator нет amd64 deb")
PY
)
curl -fL --retry 3 -o /tmp/iptvnator.deb "$url"
sudo -n apt-get install -y /tmp/iptvnator.deb
echo "IPTVnator поставлен"

#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
test "$(uname -m)" = aarch64
git clone https://github.com/amnezia-vpn/amneziawg-go.git "$work/go"
git clone https://github.com/amnezia-vpn/amneziawg-tools.git "$work/tools"
tag="$(gh api repos/amnezia-vpn/amneziawg-tools/releases/latest --jq .tag_name)"
git -C "$work/tools" checkout --detach "$tag"
go_sha="$(git -C "$work/go" rev-parse HEAD)"
tools_sha="$(git -C "$work/tools" rev-parse HEAD)"
mkdir -p "$root/src/bin" "$root/src/source"
(
  cd "$work/go"
  go mod verify
  # Outline SDK's DNS helper requires CGO for the full upstream test suite.
  CGO_ENABLED=1 go test ./...
  # The standalone gateway executable must remain independent of host libc.
  CGO_ENABLED=0 GOOS=linux GOARCH=arm64 make
)
(
  cd "$work/tools/src"
  make -j"$(nproc)" LDFLAGS=-static
)
install -m 755 "$work/go/amneziawg-go" "$root/src/bin/amneziawg-go"
install -m 755 "$work/tools/src/wg" "$root/src/bin/awg"
for bin in "$root/src/bin/amneziawg-go" "$root/src/bin/awg"; do
  readelf -h "$bin" | grep -q AArch64
  if readelf -l "$bin" | grep -q INTERP; then echo "Non-static binary: $bin" >&2; exit 1; fi
done
"$root/src/bin/amneziawg-go" --version
"$root/src/bin/awg" --version
git -C "$work/go" archive --format=tar.gz --prefix=amneziawg-go/ "$go_sha" > "$root/src/source/awg-go.tar.gz"
git -C "$work/tools" archive --format=tar.gz --prefix=amneziawg-tools/ "$tools_sha" > "$root/src/source/awg-tools.tar.gz"
export ROOT="$root" GO_SHA="$go_sha" TOOLS_SHA="$tools_sha" TOOLS_TAG="$tag"
python3 - <<'PY'
import os, json, hashlib, subprocess
from pathlib import Path
from datetime import datetime, timezone
root = Path(os.environ["ROOT"]) / "src"
data = {"architecture": "linux/arm64", "built_at": datetime.now(timezone.utc).isoformat(),
        "go_toolchain": subprocess.check_output(["go", "version"], text=True).strip(),
        "c_toolchain": subprocess.check_output(["gcc", "-dumpfullversion"], text=True).strip(),
        "components": {}}
for name, sha, archive, tag in [
    ("amneziawg-go", os.environ["GO_SHA"], "awg-go.tar.gz", None),
    ("awg", os.environ["TOOLS_SHA"], "awg-tools.tar.gz", os.environ["TOOLS_TAG"])]:
    data["components"][name] = {"commit": sha, "tag": tag,
        "sha256": hashlib.sha256((root/"bin"/name).read_bytes()).hexdigest(),
        "source_sha256": hashlib.sha256((root/"source"/archive).read_bytes()).hexdigest()}
(root/"bin/versions.json").write_text(json.dumps(data, indent=2)+"\n")
PY

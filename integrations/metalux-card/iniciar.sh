set -eu
cd "$(dirname "$0")"
gh auth status --hostname github.com
exec python bridge.py

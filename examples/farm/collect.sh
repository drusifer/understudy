#!/usr/bin/env bash
# Collect the installed packages of each Pi in the farm, one JSON line per package:
#   {"host": "pi-01", "package": "libssl3t64", "source": "openssl", "version": "3.5.4-1~deb13u1"}
# `source` and `version` are the Debian source package and its version, which is what security advisories name.
#
# usage: collect.sh <hosts-file> > hosts.jsonl
#   <hosts-file>: one ssh destination per line (a name from ~/.ssh/config, or user@address); blank lines and
#   lines starting with # are skipped. It uses your own ssh keys, runs one read-only command on each Pi, and
#   changes nothing. A Pi that cannot be reached is named on stderr and the script exits 1 at the end,
#   so a missing host is never mistaken for a clean one.
set -u

if [ $# -ne 1 ] || [ ! -r "$1" ]; then
  echo "usage: $0 <hosts-file>" >&2
  exit 2
fi

# Runs on the Pi: installed packages only (status "ii"), as JSON lines. Debian package names and versions never
# contain quotes or backslashes, so plain quoting is safe.
remote=$(cat <<'EOF'
dpkg-query -W -f='${db:Status-Abbrev}\t${Package}\t${source:Package}\t${source:Version}\n' | awk -F'\t' '$1 ~ /^ii/ { printf "{\"package\": \"%s\", \"source\": \"%s\", \"version\": \"%s\"}\n", $2, $3, $4 }'
EOF
)

failed=0
while read -r host; do
  case "$host" in "" | "#"*) continue ;; esac
  # A host is a plain name or user@address: never an ssh option (leading -) and never a character that would break
  # the JSON line written below.
  if ! [[ "$host" =~ ^[A-Za-z0-9_][A-Za-z0-9._@:%-]*$ ]]; then
    echo "collect: refusing the host '$host': not a plain host name or user@address" >&2
    failed=1
    continue
  fi
  if ! output=$(ssh -n -o BatchMode=yes -o ConnectTimeout=10 -- "$host" "$remote"); then
    echo "collect: could not read packages from $host" >&2
    failed=1
    continue
  fi
  # put the host first on every line
  printf '%s\n' "$output" | awk -v host="$host" '{ sub(/^\{/, "{\"host\": \"" host "\", "); print }'
done < "$1"

exit "$failed"

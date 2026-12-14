#!/bin/sh
# fetch raw blocks with transactions, parse, delete. Resumable.
HERE=$(cd "$(dirname "$0")" && pwd)
cd "${WORK:-./work}" || exit 1
touch done.txt
end=$(( $(date +%s) + ${1:-540} ))
awk '$3>1' list.txt | while read h id n; do
  grep -q "^$h$" done.txt && continue
  [ $(date +%s) -ge $end ] && break
  if curl -s -f -m 120 -o cur.raw "https://mempool.shrincsnet.com/api/block/$id/raw"; then
    if python3 -I "$HERE/census.py" cur.raw $h census.txt; then echo $h >> done.txt; else echo "parse fail $h" >> fail.txt; fi
  else echo "fetch fail $h" >> fail.txt; sleep 5; fi
done
wc -l < done.txt

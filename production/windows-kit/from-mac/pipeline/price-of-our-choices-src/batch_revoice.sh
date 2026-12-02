#!/bin/bash
# Re-voice remaining productions sequentially (one heavy render at a time). Keeps each current originality report.
cd "$(dirname "$0")"
while read -r K P V PREV; do
  [ -z "$K" ] && continue
  R=../episodes/$P/output/${P}_visual_originality_report.md
  [ -f "$R" ] && cp "$R" "../episodes/$P/output/${P}_visual_originality_report_${PREV}.md"
  echo "=== $P $V"
  bash revoice.sh "$K" "$P" "$V" < /dev/null 2>&1 | grep -E "^total|matched to Whisper|ambience|wrote|prerender|postrender|BLOCKED|result|rror" | cut -c1-260
done <<'LIST'
pc03s PC-03-S v2 v1
pc04s PC-04-S v2 v1
pc05s PC-05-S v2 v1
pc01 PC-01 v3 v2
pc02 PC-02 v4 v3
pc03 PC-03 v2 v1
pc04 PC-04 v4 v3
pc05 PC-05 v4 v3
LIST

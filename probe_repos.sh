#!/bin/bash
# 列出 Evenna 名下候选仓库状态与内容，判断能否直接作为预览站
read -r TOKEN < /root/.fdl_token || true
export GH_TOKEN="$TOKEN"
for r in feel-types socrates-folio evans-folio; do
  echo "=== $r ==="
  gh api "repos/Evenna/$r" --jq '"branch=\(.default_branch) pages=\(.has_pages) desc=\(.description)"' 2>&1 | head -2
  gh api "repos/Evenna/$r/contents" --jq '.[].name' 2>&1 | head -14
done

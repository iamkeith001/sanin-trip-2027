#!/bin/bash
set -eu
root="$(pwd)"
repo="$HOME/Library/Mobile Documents/com~apple~CloudDocs/製作影片動畫/_參考/shanshiba-workflow-colab"
gpu="${GPU:-G4}"
instances=2
if [[ "$gpu" != G4 ]]; then instances=1;fi
files=()
for k in "$@";do files+=("$root/shots/$k/spec.json");done
cd "$repo"
export COLAB_POLL=10
# 使用者 2026-12-17：確認影片前不要關機。預設不關，只有 STOP=1 才加 --stop-after。
stop=()
if [[ "${STOP:-0}" == 1 ]]; then stop=(--stop-after);fi
/opt/homebrew/bin/python3 -u cloud/colab_h3.py batch --h3-only ${stop[@]+"${stop[@]}"} --gpu "$gpu" --instances "$instances" "${files[@]}"
colab usage

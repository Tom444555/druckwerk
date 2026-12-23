#!/usr/bin/env bash
# Sicher einchecken und hochladen (ein zweiter Chat schreibt ins selbe Lager):  bash werkzeug/ablegen.sh "Nachricht"
# commit → fetch → rebase → Index neu → push → prüfen, ob es wirklich oben ist.
set -e
cd "$(dirname "$0")/.."; N="${1:?Nachricht fehlt}"
G=$(find . -path ./.git -prune -o -path ./werkzeug/orca -prune -o -type f -size +99M -print | head); [ -z "$G" ] || { echo "Zu groß für GitHub (> 99 MB): $G"; exit 1; }
git add -A; git diff --cached --quiet || git commit -qm "$N"
index() { python3 -c "import sys; sys.path.insert(0,'werkzeug'); import druck; from pathlib import Path; druck.index_neu(Path('auftraege'))" >/dev/null; git add -A; git diff --cached --quiet || git commit -qm "Index"; }
for i in 1 2 3; do
  git fetch -q origin main
  if ! git rebase -q origin/main; then
    F=$(git diff --name-only --diff-filter=U)
    if [ "$F" = "auftraege/index.json" ]; then git checkout -q --theirs auftraege/index.json; git add auftraege/index.json; GIT_EDITOR=true git rebase --continue >/dev/null
    else echo "KONFLIKT – von Hand lösen (beide Teile behalten), dann git rebase --continue:"; echo "$F"; exit 1; fi
  fi
  index
  git -c push.negotiate=true push -q origin HEAD:main && break || sleep 3
done
git fetch -q origin main
[ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] && echo "oben: $(git log -1 --format='%h %s')" || { echo "NICHT hochgeladen"; exit 1; }

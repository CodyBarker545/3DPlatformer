#!/bin/bash
# One Codex agent on one asset: bash Tools/run_codex_asset.sh F:/PlatformerScratch/assets/NAME
# Reads brief.md there and may write only there. Its last message is last.md, its log run.log.
D="$1"
[ -f "$D/brief.md" ] || { echo "no brief.md in $D"; exit 1; }
cd "$D" && codex exec -m gpt-6.3-astra -c model_reasoning_effort='"medium"' -s workspace-write --skip-git-repo-check -C "$D" \
 -c mcp_servers.blender.enabled=false -c mcp_servers.godot.enabled=false -c mcp_servers.node_repl.enabled=false \
 --color never -o last.md - < brief.md > run.log 2>&1
echo "codex ended: $?"; tail -5 run.log

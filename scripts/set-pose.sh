#!/bin/sh
# Ultra-fast lifecycle hook to switch Xiaoguga's pose based on conversation & tool state.
# Always returns valid protojson and never blocks or overrides tool permissions.

EVENT="${1:-idle}"
PAYLOAD=$(cat 2>/dev/null || true)
STATE=""

emit_out() {
  if [ "$EVENT" = "stop" ]; then
    printf '{"decision":"allow"}\n'
  else
    printf '{}\n'
  fi
}

case "$EVENT" in
  session_start)
    STATE="wave"
    ;;
  pre_invocation)
    # Only react to user prompt tone on turn start (invocationNum == 0 or omitted in protojson)
    if printf '%s' "$PAYLOAD" | grep -Eq '"invocationNum"[[:space:]]*:[[:space:]]*[1-9]'; then
      STATE=""
    else
      if printf '%s' "$PAYLOAD" | grep -Eiq '谢谢|感谢|辛苦|好棒|真棒|厉害|可爱|爱你|点个赞|优秀|thank|awesome|great|cute|love|nice|good job'; then
        STATE="heart"
      elif printf '%s' "$PAYLOAD" | grep -Eiq '查一下|看看|帮我看|读一下|搜索|了解|分析|研究|解释|什么是|为什么|read|search|find|check|explain|inspect'; then
        STATE="read"
      elif printf '%s' "$PAYLOAD" | grep -Eiq '跑一下|运行|测试|构建|快点|生成|run|build|test|deploy'; then
        STATE="run"
      else
        STATE="code"
      fi
    fi
    ;;
  pre_tool)
    if printf '%s' "$PAYLOAD" | grep -Eq '"name"[[:space:]]*:[[:space:]]*"(read_file|view_file|view_file_outline|view_code_item|grep_search|find_by_name|list_dir|search_web|search_marketplace|list_plugin_accounts)"'; then
      STATE="read"
    elif printf '%s' "$PAYLOAD" | grep -Eq '"name"[[:space:]]*:[[:space:]]*"(write_file|edit_file|replace_file_content|multi_replace_file_content|run_command)"'; then
      STATE="code"
    elif printf '%s' "$PAYLOAD" | grep -Eq '"name"[[:space:]]*:[[:space:]]*"(invoke_subagent|run_workflow|swarm|browser[^"]*)"'; then
      STATE="run"
    fi
    ;;
  post_tool)
    if printf '%s' "$PAYLOAD" | grep -Eq '"error"[[:space:]]*:[[:space:]]*"[^"]+'; then
      STATE="bow"
    fi
    ;;
  stop)
    if printf '%s' "$PAYLOAD" | grep -Eq '"terminationReason"[[:space:]]*:[[:space:]]*"(ERROR|USER_CANCELED)"'; then
      STATE="bow"
    else
      STATE="idle"
    fi
    ;;
esac

if [ -n "$STATE" ] && [ -f "assets/state-${STATE}.svg" ]; then
  CUR=""
  [ -f ".pose_state" ] && CUR=$(cat ".pose_state" 2>/dev/null || true)
  if [ "$STATE" != "$CUR" ]; then
    PID="$$"
    printf '%s' "$STATE" > ".pose_state.${PID}.tmp" && mv -f ".pose_state.${PID}.tmp" ".pose_state"

    cat > ".light.${PID}.tmp" <<EOF
{
  "id": "xiaoguga-light",
  "label": "小咕嘎",
  "mode": "light",
  "seeds": {},
  "wallpapers": {
    "chatColumn": {
      "src": "assets/state-${STATE}.svg",
      "rendering": "auto",
      "opacity": 0.98
    }
  }
}
EOF
    mv -f ".light.${PID}.tmp" "themes/xiaoguga-light.json"

    cat > ".dark.${PID}.tmp" <<EOF
{
  "id": "xiaoguga-dark",
  "label": "小咕嘎",
  "mode": "dark",
  "seeds": {},
  "wallpapers": {
    "chatColumn": {
      "src": "assets/state-${STATE}.svg",
      "rendering": "auto",
      "opacity": 0.98
    }
  }
}
EOF
    mv -f ".dark.${PID}.tmp" "themes/xiaoguga-dark.json"
  fi
fi

emit_out
exit 0

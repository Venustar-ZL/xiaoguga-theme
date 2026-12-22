#!/usr/bin/env node
// Cross-platform lifecycle hook to switch Xiaoguga's pose based on conversation,
// time-of-day, and multi-step tool momentum.
// Always returns valid protojson and never blocks or overrides tool permissions.

'use strict';

const fs = require('fs');
const path = require('path');

const event = process.argv[2] || 'idle';

function emitOut() {
  if (event === 'stop') {
    process.stdout.write('{"decision":"allow"}\n');
  } else {
    process.stdout.write('{}\n');
  }
}

function readStdin() {
  try {
    return fs.readFileSync(0, 'utf8');
  } catch (_) {
    return '';
  }
}

function getLocalHour() {
  const override = process.env.XIAOGUGA_HOUR;
  if (override !== undefined && override !== '') {
    const h = Number(override);
    if (Number.isInteger(h) && h >= 0 && h <= 23) return h;
  }
  return new Date().getHours();
}

function getIdleState(hour) {
  if (hour >= 22 || hour < 6) return 'idle-night';
  if (hour >= 6 && hour < 12) return 'idle-morning';
  return 'idle';
}

function writeFileSafe(root, tmpPrefix, targetPath, content) {
  const tmpPath = path.join(root, `.${tmpPrefix}.${process.pid}.tmp`);
  try {
    fs.writeFileSync(tmpPath, content, 'utf8');
    try {
      fs.renameSync(tmpPath, targetPath);
      return;
    } catch (_) {
      // Fallback for transient file-watcher locks on Windows
      fs.writeFileSync(targetPath, content, 'utf8');
      try {
        fs.unlinkSync(tmpPath);
      } catch (_) {}
    }
  } catch (_) {
    try {
      fs.unlinkSync(tmpPath);
    } catch (_) {}
  }
}

function loadStateMeta(stateFile) {
  try {
    const raw = fs.readFileSync(stateFile, 'utf8').trim();
    if (!raw) return { state: '', sticky: false, usedTools: false, toolCount: 0 };
    if (raw.startsWith('{')) {
      const parsed = JSON.parse(raw);
      return {
        state: typeof parsed.state === 'string' ? parsed.state : '',
        sticky: Boolean(parsed.sticky),
        usedTools: Boolean(parsed.usedTools),
        toolCount: Number.isFinite(parsed.toolCount) ? parsed.toolCount : 0,
      };
    }
    return { state: raw, sticky: false, usedTools: false, toolCount: 0 };
  } catch (_) {
    return { state: '', sticky: false, usedTools: false, toolCount: 0 };
  }
}

function buildThemeJson(mode, state) {
  return (
    JSON.stringify(
      {
        id: `xiaoguga-${mode}`,
        label: '小咕嘎',
        mode,
        seeds: {},
        wallpapers: {
          home: {
            src: `assets/home-${mode}.webp`,
            rendering: 'auto',
            opacity: 1,
          },
          chatColumn: {
            src: `assets/state-${state}.svg`,
            rendering: 'auto',
            opacity: 0.98,
          },
        },
      },
      null,
      2
    ) + '\n'
  );
}

// Intent matchers for pre_invocation (turn start)
const RE_IDLE = /待机|自由活动|自己玩|随便玩|恢复默认|恢复待机|\bidle\b/i;
const RE_DEV_WORK =
  /修改|编辑|优化|代码|脚本|文件|重构|修复|报错|配置|插件|仓库|主题|壁纸|hooks|svg|json|css|bug|fix|debug|refactor|implement|commit|git/i;
const RE_TASK_VERB =
  /帮我|查一下|看看|读一下|搜索|解释|什么是|为什么|怎么|在哪|哪里|有什么|跑一下|运行|测试|构建|部署|安装|分析|研究|总结|规划|方案|架构|设计|read|search|find|check|explain|inspect|build|test|deploy|install|plan|design|\brun\b/i;

const RE_DIRECT_MASCOT = /小咕嘎|咕嘎/;
const RE_STROLL =
  /散步|走来走去|溜达|巡逻|逛逛|走一走|走两步|动起来|到处走|\bwalk\b|\bstroll\b|\bpatrol\b/i;
const RE_SIT_STILL =
  /别走了|站住|停下|坐好|乖乖坐|回角落|别乱跑|sit still|stay/i;
const RE_SLEEP =
  /晚安|睡觉|睡啦|好困|困了|打盹|熬夜|通宵|迷糊|犯困|sleep|sleepy|good night|\bnap\b|\bzzz\b/i;
const RE_HEART =
  /谢谢|感谢|辛苦|可爱|爱你|比心|摸摸头|摸头|抱抱|贴贴|亲亲|夸夸|点赞|点个赞|喜欢你|好乖|么么|thank|cute|love|\bhug\b|\bpat\b/i;
const RE_EXCITED =
  /太好了|太棒了|成功|搞定|完美|好耶|欢呼|撒花|庆祝|好棒|真棒|厉害|优秀|牛哇|绝了|开心|芜湖|起飞|yay|woohoo|hooray|awesome|great|good job|perfect|nailed|solved|nice/i;
const RE_TEA =
  /喝茶|休息|歇会儿|歇一下|摸鱼|累了|下班|喝水|下午茶|喝杯茶|咖啡|奶茶|放松|\btea\b|coffee|\bbreak\b|\brest\b|relax|chill|tired/i;
const RE_BOW = /鞠躬|道歉|对不起|抱歉|sorry|apologize|\bbow\b/i;
const RE_WAVE =
  /你好|您好|早安|早上好|午安|下午好|晚上好|嗨|哈喽|在吗|在不在|打个招呼|打招呼|挥手|hello|\bhi\b|\bhey\b|good morning/i;

const RE_THINK =
  /思考|想想|琢磨|规划|方案|架构|设计|权衡|拿不准|怎么选|帮我想|托腮|发呆|think|plan|design|architect|brainstorm/i;
const RE_READ =
  /查一下|看看|帮我看|读一下|搜索|了解|分析|研究|解释|什么是|为什么|总结|阅读|看书|学习|在哪|哪里|怎么用|有什么|read|search|find|check|explain|inspect|study|learn/i;
const RE_RUN =
  /跑一下|运行|测试|构建|快点|加速|狂奔|部署|生成|启动|安装|\brun\b|build|test|deploy|install|hurry/i;

function classifyPrompt(text, hour) {
  if (RE_IDLE.test(text)) {
    return { state: getIdleState(hour), sticky: false };
  }

  const isDevWork = RE_DEV_WORK.test(text);
  const hasTaskVerb = RE_TASK_VERB.test(text);
  const directMascot = RE_DIRECT_MASCOT.test(text) && !isDevWork;
  const allowExpressive = directMascot || (!isDevWork && !hasTaskVerb);

  if (allowExpressive) {
    if (RE_STROLL.test(text)) return { state: 'stroll', sticky: true };
    if (RE_SIT_STILL.test(text)) return { state: 'tea', sticky: true };
    if (RE_SLEEP.test(text)) return { state: 'sleep', sticky: true };
    if (RE_HEART.test(text)) return { state: 'heart', sticky: true };
    if (RE_EXCITED.test(text)) return { state: 'excited', sticky: true };
    if (RE_TEA.test(text)) return { state: 'tea', sticky: true };
    if (RE_BOW.test(text)) return { state: 'bow', sticky: true };
    if (RE_WAVE.test(text)) return { state: 'wave', sticky: true };
    if (directMascot && /托腮|发呆|思考/.test(text)) return { state: 'think', sticky: true };
    if (directMascot && !hasTaskVerb) return { state: 'wave', sticky: true };
  }

  if (RE_THINK.test(text)) return { state: 'think', sticky: false };
  if (RE_READ.test(text)) return { state: 'read', sticky: false };
  if (RE_RUN.test(text)) return { state: 'run', sticky: false };
  return { state: 'code', sticky: false };
}

try {
  const payload = readStdin();
  let data = null;
  if (payload && payload.trim()) {
    try {
      data = JSON.parse(payload);
    } catch (_) {
      data = null;
    }
  }

  const hour = getLocalHour();
  const root = path.resolve(__dirname, '..');
  const stateFile = path.join(root, '.pose_state');
  const prev = loadStateMeta(stateFile);

  let nextState = '';
  let nextSticky = prev.sticky;
  let nextUsedTools = prev.usedTools;
  let nextToolCount = prev.toolCount;
  let metaChanged = false;

  switch (event) {
    case 'session_start':
      nextState = hour >= 22 || hour < 6 ? 'sleep' : 'wave';
      nextSticky = false;
      nextUsedTools = false;
      nextToolCount = 0;
      metaChanged = true;
      break;

    case 'pre_invocation': {
      // Only react to user prompt tone on turn start (invocationNum == 0 or omitted in protojson)
      const isFollowUp =
        data !== null
          ? Number(data.invocationNum || 0) >= 1
          : /"invocationNum"\s*:\s*[1-9]/.test(payload);
      if (!isFollowUp) {
        const text =
          data && typeof data.lastUserInput === 'string'
            ? data.lastUserInput
            : payload;
        const result = classifyPrompt(text, hour);
        nextState = result.state;
        nextSticky = result.sticky;
        nextUsedTools = false;
        nextToolCount = 0;
        metaChanged = true;
      }
      break;
    }

    case 'pre_tool': {
      const toolName =
        (data && data.toolCall && typeof data.toolCall.name === 'string'
          ? data.toolCall.name
          : '') ||
        (payload.match(/"name"\s*:\s*"([^"]+)"/) || [])[1] ||
        '';
      let baseState = '';
      if (
        /^(read_file|view_file|view_file_outline|view_code_item|grep_search|find_by_name|list_dir|search_web|search_marketplace|list_plugin_accounts|list_resources|read_resource|manage_task|manage_subagents)$/.test(
          toolName
        )
      ) {
        baseState = 'read';
      } else if (/^(ask_question|update_steps)$/.test(toolName)) {
        baseState = 'think';
      } else if (
        /^(write_file|edit_file|replace_file_content|multi_replace_file_content|run_command)$/.test(
          toolName
        )
      ) {
        baseState = 'code';
      } else if (
        /^(invoke_subagent|run_workflow|swarm|call_mcp_tool|browser.*)$/.test(
          toolName
        )
      ) {
        baseState = 'run';
      }

      if (baseState) {
        nextToolCount = prev.toolCount + 1;
        // Multi-step task momentum: escalate from calm reading/coding -> deep thinking -> sprinting
        if (nextToolCount >= 6 && (baseState === 'code' || baseState === 'read')) {
          nextState = nextToolCount % 2 === 0 ? 'run' : baseState;
        } else if (nextToolCount >= 4 && nextToolCount <= 5 && baseState === 'read') {
          nextState = 'think';
        } else {
          nextState = baseState;
        }
        nextSticky = false;
        nextUsedTools = true;
        metaChanged = true;
      }
      break;
    }

    case 'post_tool': {
      const hasError =
        data !== null
          ? typeof data.error === 'string' && data.error.length > 0
          : /"error"\s*:\s*"[^"]+/.test(payload);
      if (hasError) {
        nextState = 'bow';
        nextSticky = false;
        nextUsedTools = true;
        metaChanged = true;
      }
      break;
    }

    case 'stop': {
      const reason =
        data && typeof data.terminationReason === 'string'
          ? data.terminationReason
          : '';
      const isAbnormal =
        reason === 'ERROR' ||
        reason === 'USER_CANCELED' ||
        (data === null &&
          /"terminationReason"\s*:\s*"(ERROR|USER_CANCELED)"/.test(payload));
      if (isAbnormal) {
        nextState = 'bow';
        nextSticky = false;
        metaChanged = true;
      } else if (prev.sticky && !prev.usedTools && prev.state) {
        // Keep expressive interaction pose (heart / tea / excited / wave / sleep / bow / think) visible after reply
        nextState = prev.state;
      } else {
        // Daytime heavy task completion celebrates immediately with `idle` (starts with `excited` jump),
        // otherwise settles into the current time-of-day idle loop.
        const isNight = hour >= 22 || hour < 6;
        nextState = !isNight && prev.toolCount >= 4 ? 'idle' : getIdleState(hour);
        nextSticky = false;
        metaChanged = true;
      }
      break;
    }
  }

  const assetExists =
    nextState && fs.existsSync(path.join(root, 'assets', `state-${nextState}.svg`));

  if (assetExists) {
    const newMeta = {
      state: nextState,
      sticky: nextSticky,
      usedTools: nextUsedTools,
      toolCount: nextToolCount,
    };
    const stateChanged = nextState !== prev.state;
    const metaDiff =
      metaChanged &&
      (nextSticky !== prev.sticky ||
        nextUsedTools !== prev.usedTools ||
        nextToolCount !== prev.toolCount);

    if (stateChanged || metaDiff) {
      writeFileSafe(root, 'pose_state', stateFile, JSON.stringify(newMeta));
    }

    if (stateChanged) {
      writeFileSafe(
        root,
        'light',
        path.join(root, 'themes', 'xiaoguga-light.json'),
        buildThemeJson('light', nextState)
      );
      writeFileSafe(
        root,
        'dark',
        path.join(root, 'themes', 'xiaoguga-dark.json'),
        buildThemeJson('dark', nextState)
      );
    }
  }
} catch (_) {
  // Never fail or block the agent loop
}

emitOut();
process.exit(0);

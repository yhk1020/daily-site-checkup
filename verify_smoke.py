#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_smoke —— 自进化回归的**真功能 smoke**（第二道闸）。

quick_check 只证明“能编译、能导入”；它看不见补丁有没有把决策口、自学习、
沙箱、目标枚举这些真实契约改坏。本脚本用最小、无网络、无 LLM 的真实调用
检查这些契约；失败即 exit 1，让 code_evolution 的 core 闸回滚补丁。

只读纪律：不改数据、不调模型；沙箱只写项目根 tmp 下的临时目录。
输出格式与 regression._parse_result 对齐：`N 通过, M 失败`。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGE = os.path.join(HERE, "anxi_bridge")
for _p in (BRIDGE, HERE):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)

_passed = 0
_failed = 0


def _ok(msg: str) -> None:
    global _passed
    _passed += 1
    print("PASS " + msg)


def _bad(msg: str) -> None:
    global _failed
    _failed += 1
    print("FAIL " + msg)


# 1) 决策口 prompt 契约：真的能生成一段包含「选哪件」与 active goals 的提示
try:
    import organ_dispatch as _od
    inv = {
        "directive": "终极目标搞钱，其它自己研究",
        "active_goals": [
            {"description": "研究在网络上赚钱（比如挖漏洞、接赏金）",
             "priority": 10, "completed": 0, "total": 4,
             "next_step": "找平台：找赏金/漏洞平台"},
        ],
        "owner_notes": [], "owner_push": "", "repeat_note": "",
        "last_dispatch": {}, "none_streak_warning": "",
        "repeat_failure_warning": "", "last_reply": "",
        "money_paths": [], "builtin_line": "", "grown_lines": [],
        "grown_names": "", "organ_note": "", "organ_lines": [], "facts": [],
        "top_desires": [], "recent_thread": [], "current_intention": "",
    }
    _p = _od._prompt(inv)
    if "选哪件" in _p and "可以直接推进" in _p and "研究在网络上赚钱" in _p:
        _ok("organ_dispatch._prompt 决策口与 active goals 契约")
    else:
        _bad("organ_dispatch._prompt 缺少决策/active goals 段落")
except Exception as _e:  # noqa: BLE001
    _bad("organ_dispatch._prompt 异常: %r" % (_e,))

# 2) 自学习题目判定契约（静态、不读大账本）
try:
    import self_learning as _sl
    if (_sl.SelfLearningEngine._looks_like_learning_question("如何验证自学习的题目来源")
            and not _sl.SelfLearningEngine._looks_like_learning_question("今天有点累")):
        _ok("self_learning 题目判定契约")
    else:
        _bad("self_learning 题目判定契约不符")
except Exception as _e:  # noqa: BLE001
    _bad("self_learning 题目判定异常: %r" % (_e,))

# 3) 自进化沙箱契约：用当前源码走一次真实沙箱导入
try:
    import code_evolution as _ce
    _src = open(os.path.join(BRIDGE, "bug_diagnostic.py"),
                encoding="utf-8", errors="replace").read()
    _r = _ce.CodeEvolutionEngine._sandbox_subprocess("bug_diagnostic", _src)
    if _r.get("ok"):
        _ok("code_evolution 沙箱导入契约")
    else:
        _bad("code_evolution 沙箱未通过: %r" % (_r.get("error") or _r.get("stderr"),))
except Exception as _e:  # noqa: BLE001
    _bad("code_evolution 沙箱异常: %r" % (_e,))

# 4) 目标/任务枚举契约（账本状态机被改坏会在这里炸）
try:
    import goal_engine as _ge
    if (_ge.GoalStatus.ACTIVE.value == "active"
            and _ge.TaskStatus.PENDING.value == "pending"):
        _ok("goal_engine 状态枚举契约")
    else:
        _bad("goal_engine 状态枚举值漂移")
except Exception as _e:  # noqa: BLE001
    _bad("goal_engine 状态枚举异常: %r" % (_e,))

# 5) 唯一线读取契约（不重核、不写）
try:
    import self_thread as _st
    _rows = _st.recent(5, reverify=False)
    if isinstance(_rows, list):
        _ok("self_thread.recent 读取契约")
    else:
        _bad("self_thread.recent 返回非 list")
except Exception as _e:  # noqa: BLE001
    _bad("self_thread.recent 异常: %r" % (_e,))

print("%d 通过, %d 失败" % (_passed, _failed))
sys.exit(0 if _failed == 0 else 1)

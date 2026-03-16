# ok-ww Skill

AI Agent 自动化 skill，用于通过 Claude Code / OpenClaw 控制 [ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves) 游戏自动化工具。

## 前置条件

- [ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves) 已安装并可运行
- Python 3.10+，已安装 `psutil`（`pip install psutil`）
- Windows 系统（管理员权限）

## 安装

1. 克隆本仓库到 `.openclaw/workspace/skills/ok-ww`（或任意位置）：

```bash
git clone https://github.com/ParanoidAlarmist/ok-ww-skill.git .openclaw/workspace/skills/ok-ww
```

2. 设置 `OKWW_DIR` 环境变量指向 ok-wuthering-waves 项目根目录：

```bash
export OKWW_DIR=/path/to/ok-wuthering-waves
```

3. 验证安装：

```bash
python .openclaw/workspace/skills/ok-ww/scripts/ww_bridge.py status
```

## 环境变量

| 变量 | 必需 | 说明 | 默认值 |
|------|------|------|--------|
| `OKWW_DIR` | **是** | ok-wuthering-waves 项目根目录 | 无（必须手动设置） |
| `OKWW_PYTHON` | 否 | Python 解释器路径 | 当前 `sys.executable` |

## 支持的任务

| 任务 | 说明 |
|------|------|
| DailyTask | 日常一条龙 |
| FarmEchoTask | 刷声骸 |
| AutoRogueTask | 肉鸽 |
| ForgeryTask | 凝素领域 |
| NightmareNestTask | 梦魇巢穴 |
| SimulationTask | 模拟训练 |
| TacetTask | 无音区 |
| EnhanceEchoTask | 强化声骸 |
| ChangeEchoTask | 修改声骸配置 |
| DiagnosisTask | 环境诊断 |

## 使用示例

在 Claude Code 中直接说：

- "帮我刷日常"
- "刷 10 次声骸，Boss 选 Lorelei"
- "跑一下诊断"
- "停止当前任务"

或使用 `/ww` 命令：

```
/ww daily
/ww farm-echo
/ww diagnose
```

## License

MIT

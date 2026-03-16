# ok-ww Skill

OpenClaw skill，用于控制 [ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves) 游戏自动化工具。

## 前置条件

- [ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves) 已安装并可运行

## 安装

1. 克隆本仓库到 `.openclaw/workspace/skills/ok-ww`（或任意位置）：

```bash
git clone https://github.com/ParanoidAlarmist/ok-ww-skill.git .openclaw/workspace/skills/ok-ww
```

2. 复制配置模板并编辑：

```bash
cp .openclaw/workspace/skills/ok-ww/config.example.json .openclaw/workspace/skills/ok-ww/config.json
```

编辑 `config.json`，填入 ok-wuthering-waves 项目路径和 Python 解释器路径：

```json
{
    "okww_dir": "C:\\path\\to\\ok-wuthering-waves",
    "python": "C:\\path\\to\\python.exe"
}
```

3. 验证安装：

```bash
python .openclaw/workspace/skills/ok-ww/scripts/ww_bridge.py status
```

## 配置

配置文件为 `config.json`（从 `config.example.json` 复制）：

| 字段 | 必需 | 说明 |
|------|------|------|
| `okww_dir` | **是** | ok-wuthering-waves 项目根目录 |
| `python` | **是** | Python 解释器路径（ok-ww PYTHON环境路径） |

也支持环境变量 `OKWW_DIR` / `OKWW_PYTHON` 作为备选（config.json 优先）。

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

OpenClaw内直接说：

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

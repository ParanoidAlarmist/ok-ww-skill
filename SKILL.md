---
name: ok-ww
description: "鸣潮(Wuthering Waves)游戏自动化 skill。支持刷日常、刷声骸、凝素领域、梦魇、肉鸽、模拟、无音区、诊断等任务。"
user-invocable: true
metadata: { "openclaw": { "emoji": "🎮", "os": ["win32"], "requires": { "bins": ["python"] } } }
---

# ok-ww: 鸣潮自动化控制

通过桥接脚本控制 ok-wuthering-waves 游戏自动化工具。

## 桥接脚本

- **路径**: `{baseDir}/scripts/ww_bridge.py`
- **调用方式**: `python {baseDir}/scripts/ww_bridge.py <subcommand> [args]`

配置文件 `{baseDir}/config.json`（从 `config.example.json` 复制）：
- `okww_dir`（**必需**）— ok-wuthering-waves 项目根目录
- `python`（**必需**）— Python 解释器路径（需包含 PySide6 等 ok-ww 依赖）

也支持环境变量 `OKWW_DIR` / `OKWW_PYTHON` 作为备选。

## 任务映射表

| 命令 | 任务# | 名称 | 中文触发词 |
|------|-------|------|-----------|
| `/ww daily` | 1 | DailyTask | 日常, 每日, 一条龙 |
| `/ww farm-echo` | 2 | FarmEchoTask | 刷声骸, 刷4C, farm |
| `/ww rogue` | 3 | AutoRogueTask | 肉鸽, rogue |
| `/ww forgery` | 4 | ForgeryTask | 凝素领域, forgery |
| `/ww nightmare` | 5 | NightmareNestTask | 梦魇, nightmare |
| `/ww simulation` | 6 | SimulationTask | 模拟, simulation |
| `/ww tacet` | 7 | TacetTask | 无音区, tacet |
| `/ww enhance` | 8 | EnhanceEchoTask | 强化声骸 |
| `/ww change-echo` | 9 | ChangeEchoTask | 修改声骸 |
| `/ww diagnose` | 10 | DiagnosisTask | 诊断 |

## Agent 工作流

### Step 1: 检查状态

```bash
python {baseDir}/scripts/ww_bridge.py status
```

返回 JSON：`{"game_running": bool, "okww_running": bool, "okww_pid": int|null}`

- `okww_running` 为 true → 告知用户有任务运行中，询问是否停止
- `game_running` 为 false → ok-ww 会自动启动游戏

### Step 2: 配置任务（如需要）

用户带参数时（如 "刷10次声骸 Boss选Lorelei"），先修改配置：

```bash
python {baseDir}/scripts/ww_bridge.py config <task#>
python {baseDir}/scripts/ww_bridge.py config <task#> --set "key=value"
```

字段参考 `{baseDir}/references/tasks.md`。

### Step 3: 运行任务

`run` 启动进程后立即返回：

```bash
python {baseDir}/scripts/ww_bridge.py run <task#>
```

### Step 4: 等待完成（后台）

用 `run_in_background: true` 运行 `wait`：

```bash
python {baseDir}/scripts/ww_bridge.py wait --timeout 300
```

- `completed` → 汇报结果；`running` → 再次 `wait`

### 其他命令

```bash
python {baseDir}/scripts/ww_bridge.py list-tasks      # 列出任务
python {baseDir}/scripts/ww_bridge.py launch-game      # 启动游戏
python {baseDir}/scripts/ww_bridge.py stop             # 停止 ok-ww
python {baseDir}/scripts/ww_bridge.py logs --tail 20   # 查看日志
```

## 注意事项

1. **管理员权限**: ok-ww 需要管理员权限，桥接脚本会检测并提醒
2. **GUI 窗口**: PySide6 窗口以最小化启动，`-e` 参数使任务完成后自动退出
3. **长时间任务**: FarmEchoTask 可能运行数小时，告知用户并提供 `stop` 能力
4. **单实例**: 同时只能运行一个 ok-ww 实例，运行时不可修改配置

## 参考文档

任务详细配置选项见 `{baseDir}/references/tasks.md`。

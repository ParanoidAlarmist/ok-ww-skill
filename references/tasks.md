# 任务配置参考

每个任务的配置存储在 `configs/<TaskName>.json`。以下是各任务的可配置字段。

---

## 1. DailyTask (日常一条龙)

配置文件: `configs/DailyTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| Which to Farm | drop_down | Tacet Suppression | 可选: `Tacet Suppression`, `Forgery Challenge`, `Simulation Challenge` |
| Which Tacet Suppression to Farm | int | 1 | F2 列表中的编号 (从 1 开始) |
| Which Forgery Challenge to Farm | int | 1 | F2 列表中的编号 (从 1 开始) |
| Material Selection | drop_down | Shell Credit | 可选: `Resonator EXP`, `Weapon EXP`, `Shell Credit` |
| Auto Farm all Nightmare Nest | bool | false | 自动刷全部梦魇巢穴 |
| Farm Nightmare Nest for Daily Echo | bool | true | 需要时刷 1 个梦魇巢穴完成日常声骸任务 |

---

## 2. FarmEchoTask (刷声骸)

配置文件: `configs/FarmEchoTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| Boss | drop_down | Other | 可选: `Other`, `Hyvatia`, `Fallacy of No Return`, `Sentry Construct`, `Lorelei`, `Lioness of Glory`, `Nightmare: Hecate`, `Fenrico` |
| Repeat Farm Count | int | 10000 | 重复刷取次数 |
| Combat Wait Time | int | 0 | 每次战斗前等待秒数 (设置后覆盖 Boss 配置) |
| Echo Pickup Method | drop_down | Walk | 可选: `Yolo`, `Run in Circle`, `Walk` |
| Use Liberation | bool | true | 是否使用共鸣解放 (关闭可节省时间) |

---

## 3. AutoRogueTask (肉鸽)

配置文件: `configs/AutoRogueTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| _enabled | bool | true | 是否启用 |
| Stop When Treasure Found | bool | false | false = 体力足够时领取宝箱继续; true = 发现宝箱后停止 |

内部黑名单 buff: 雷暴, 旋风, 矛盾晶体
内部白名单 buff: 心流, 悲鸣纪, 余音贝, 齿轮之心, 全知之眼, 指南针, 医疗箱, 妄语的残谱, 激越的残谱

---

## 4. ForgeryTask (仿生)

配置文件: `configs/ForgeryTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| Which Forgery Challenge to Farm | int | 1 | F2 列表中的编号 (从 1 开始, 共 15 个) |

每次消耗 40 体力。

---

## 5. NightmareNestTask (梦魇巢穴)

配置文件: `configs/NightmareNestTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| _enabled | bool | true | 是否启用 |
| Which to Farm | multi_selection | ["Nightmare Purification", "Tacet Discord Nest"] | 可选: `Nightmare Purification`, `Tacet Discord Nest` |

---

## 6. SimulationTask (模拟)

配置文件: `configs/SimulationTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| Material Selection | drop_down | Shell Credit | 可选: `Resonator EXP`, `Weapon EXP`, `Shell Credit` |

每次消耗 40 体力。

---

## 7. TacetTask (无音区)

配置文件: `configs/TacetTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| Which Tacet Suppression to Farm | int | 1 | F2 列表中的编号 (从 1 开始, 共 16 个) |

---

## 8. EnhanceEchoTask (强化声骸)

配置文件: `configs/EnhanceEchoTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| 必须有双爆 | bool | true | 声骸最终必须同时拥有暴击和暴击伤害，不足则丢弃 |
| 双爆出现之前必须全有效词条 | bool | true | 双爆出现前所有词条必须在有效词条列表中 |
| 双爆总计>= | float | 13.8 | 暴击 + (爆伤/2) 需 >= 此值 |
| 首条双爆>= | float | 6.9 | 第一条暴击或暴击伤害需 >= 此值 (爆伤/2) |
| 有效词条>= | int | 3 | 满级时需达到的有效词条数量，不足则丢弃 |
| 第一条必须为有效词条 | bool | true | 第一个副词条必须在有效词条列表中 |
| 有效词条 | multi_selection | ["暴击", "暴击伤害", "攻击百分比"] | 可选: `暴击伤害`, `暴击`, `攻击百分比`, `生命百分比`, `防御百分比`, `攻击`, `生命`, `防御`, `共鸣效率`, `普攻伤害加成`, `重击伤害加成`, `共鸣解放伤害加成`, `共鸣技能伤害加成` |

---

## 9. ChangeEchoTask (修改声骸)

配置文件: `configs/ChangeEchoTask.json`

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| 目标属性 | drop_down | 攻击 | 可选: `攻击`, `暴击伤害`, `暴击`, `生命`, `防御`, `共鸣效率`, `冷凝伤害加成`, `热熔伤害加成`, `导电伤害加成`, `气动伤害加成`, `衍射伤害加成`, `湮灭伤害加成` |

---

## 10. DiagnosisTask (诊断)

配置文件: `configs/DiagnosisTask.json`

无可配置字段。用于诊断游戏和 ok-ww 环境问题。

---

## 配置修改示例

```bash
# 修改刷声骸 Boss 为 Lorelei，刷 5 次
ww_bridge.py config 2 --set "Boss=Lorelei" "Repeat Farm Count=5"

# 修改日常任务刷仿生
ww_bridge.py config 1 --set "Which to Farm=Forgery Challenge" "Which Forgery Challenge to Farm=3"

# 修改强化声骸的有效词条
ww_bridge.py config 8 --set '有效词条=["暴击", "暴击伤害", "攻击百分比", "共鸣效率"]'

# 修改声骸目标属性为暴击伤害
ww_bridge.py config 9 --set "目标属性=暴击伤害"
```

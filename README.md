# 训练打卡系统 · 配置驱动（可复用）

本仓库托管囚徒健身加速进阶训练打卡页，采用**配置驱动架构**：一份 `plan.json` 是唯一事实来源，页面与计划文档都由生成器派生，杜绝"两套方案并行"。

## 当前文件

| 文件 | 作用 |
|---|---|
| `index.html` | 第一阶段打卡页（GitHub Pages 入口） |
| `plan.json` | 第一阶段配置：日期区间、周模板 + 分段切换、7 阶段处方、基线、动作要领、复测日、私有数据仓库 |
| `generate.py` | 生成器：读配置 → 产出 HTML + Markdown 文档 |
| `训练计划_加速进阶.md` | 由配置自动生成的计划文档（勿手动编辑） |
| `baseline-checkin.html` | 基线测试打卡页（2026-12-16 已完成） |

## 在线打卡

`https://acesaint.github.io/daily-strength-training/`

页面代码在公开仓库，打卡数据**不写进公开仓库**。默认先写本机浏览器 localStorage；在页面顶部「GitHub 云同步」里粘贴一次细粒度 PAT 后，数据自动同步到私有仓库 `acesaint/daily-strength-training-data` 的 `data/checkin.json`（分支取仓库默认分支）。换电脑/网络打开同一网址，粘贴同一令牌即可继续；令牌只存本机浏览器，不进代码、不进备份导出。

令牌创建：GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens；Resource owner 选 `acesaint`，Repository access 只选 `daily-strength-training-data`，Permissions 只勾 Contents: read and write，建议 90 天过期。页面里有预填链接。连接失败或断网时数据仍留在本机，恢复后点「立即同步」即可补传。首次连接请在**已有数据的那台设备**上操作，页面会把本地记录作为初始内容上传到空仓库。

## 第二阶段如何复用（核心）

第一阶段结束（2027-01-31）后，做三件事即可生成阶段 2，无需重写代码：

1. **复制配置**：`cp plan.json plan2.json`
2. **改配置**（只改这几处）：
   - `meta.stage` / `meta.stageName`：改为「第二阶段 · …」
   - `meta.start` / `meta.end`：新日期区间
   - `meta.checkinKey`：改为 `convict_checkin_v2`（新阶段独立存储，不覆盖旧数据）
   - `meta.prevStageKey`：填 `convict_checkin_v1`（页面会自动把 1/27 复测值结转为新基线）
   - `phases`：每阶段的四艺处方、走跑、单车目标
   - `retestDates`：新复测日；`baseline.items`：用复测后的新值
   - `weeklyTemplate`：新阶段直接写成熟模板；`templateChanges` 若已完成切换可清空为 `[]`（历史分段只在第一阶段需要）
   - `github.path`：建议改为 `data/checkin-v2.json`，让各阶段数据文件分开；`tokenKey` 可沿用，令牌无需重新创建
3. **生成并推送**：
   ```
   python3 generate.py plan2.json phase2.html
   ```
   产出 `phase2.html` + `训练计划_<阶段名>.md`，推送后可用新链接或设为首页。

关键机制：`prevStageKey` 让页面打开时自动读取上一阶段的复测记录，把复测值显示为新基线——**数据连续，不用手动抄**。

## 8 处自检修复（2026-12-16）

1. 文档与页面两套方案并行 → 同源生成，旧文档已标废弃
2. 生成器躺在临时目录会丢 → 配置+生成器入库版本化
3. "今天"高亮用 UTC 时区错一天 → 改本地日期 `localToday()`
4. 有氧 7 周不进阶 → 按阶段递进（单车 20→35–40′，走跑同步进阶）
5. 两页数据孤岛 → 打卡页自动读基线页实测值
6. 本地/线上双副本漂移 → 配置即事实来源，推送前从配置重生成
7. 无自动定位今天 → 打开即定位 + "回到今天"按钮
8. 关节疼痛无联动 → 选"疼痛"即弹出强制降级指引

## 设计原则（第一性原理）

- 力量隔天，符合 43 岁恢复节奏与超量恢复
- 模板按日期分段生效：`weeklyTemplate` 为基础模板，`templateChanges` 可按 `from` 日期覆盖；本周（至 12/20）保留旧模板、12/21 起切换为周一/三/五力量、周四恢复、周六走跑
- 分段切换的理由：避免「力量→走跑→力量」侵占下肢恢复窗；走跑移到周六，紧接周日休息；复测日按日期覆盖模板，只测不练
- 按基线分级、加速但不跳级；升式后从低次数起步、3 秒离心护肌腱
- 达标制进阶（次数 + 质量 + 无关节不适），非日历制
- 22 项交互自检覆盖：日期结构、打卡回写、统计、时区、数据打通、关节联动、复测、阶段复用

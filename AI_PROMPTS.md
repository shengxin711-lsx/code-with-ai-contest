# AI 交互记录 — 5G 路测信号可视化看板

> 记录日期: 2026-05-10
> 任务: 基于 Streamlit 构建 5G 路测信号数据可视化看板

## 需求概述

用户提供了一份 CSV 模拟 5G 路测数据集（signal_samples.csv，500 条记录，覆盖上海市区），要求构建一个 Streamlit 交互式 Web 看板，包含以下功能：

- 🟢 基础：数据加载、信号散点地图（RSRP 变色）、数据概览图表
- 🟡 进阶：侧边栏联动筛选、3D 柱状地图、代码注释 + 单元测试

输出成果：app.py、test_app.py、requirements.txt、README.md、AI_PROMPTS.md

## 设计决策

通过 brainstorming 流程，逐项确认以下技术选择：

| 决策点 | 候选方案 | 最终选择 | 原因 |
|--------|----------|----------|------|
| 地图引擎 | st.map / pydeck / plotly | **pydeck** | 2D+3D 统一风格，GPU 加速，500 点毫无压力 |
| RSRP 中间值配色 | 黄色/渐变/连续 | **黄橙渐变过渡** | 行业信号热力图惯例，视觉自然 |
| 3D 地图布局 | 同页下方 / Tab 页 | **同页下方** | 一页到底，演示友好 |
| 统计图表 | 双图并排 / 单柱状 / 单饼 | **双图并排** | 信息密度刚好，频段+终端同时展示 |

## 技术架构

- **Streamlit** — Web 应用框架（wide 布局）
- **pydeck** — 2D ScatterplotLayer + 3D ColumnLayer（Mapbox 底图）
- **pandas** — CSV 数据加载、过滤、聚合
- **matplotlib** — 柱状图 + 饼图
- **pytest** — 14 个单元测试

## RSRP 色映射

5 点线性渐变，RGB 插值：

| RSRP | 颜色 | RGB |
|------|------|------|
| >= -70 dBm | 绿 | (46, 204, 64) |
| -90 dBm | 黄 | (255, 235, 59) |
| -100 dBm | 橙 | (255, 152, 0) |
| -110 dBm | 红 | (244, 67, 54) |
| <= -120 dBm | 深红 | (183, 28, 28) |
| NaN/None/inf | 灰 | (128, 128, 128) |

## 实施过程

采用 Subagent-Driven Development 流程，共 8 个 Task：

1. **Task 1 — 依赖声明**：创建 requirements.txt（streamlit, pandas, pydeck, matplotlib, pytest）
2. **Task 2 — 数据加载 + 色映射**：实现 load_data() 和 rsrp_to_color()，编写 5 个基础测试。经两轮 code review 后修复了 NaN 处理、边界值测试等 5 个问题，最终 14 个测试通过
3. **Task 3 — RSRP 色映射独立测试**：在 Task 2 修复中已吸收，追加 7 个边界值 + 插值测试 + 1 个 NaN 测试
4. **Task 4 — 数据筛选函数**：实现 filter_dataframe()，含列校验和索引重置。编写 5 个筛选测试。经 code review 后追加列缺失 ValueError 测试，最终 20 个测试通过
5. **Task 5 — Streamlit 主界面**：侧边栏（频段多选、RSRP 滑动条、终端多选）、4 个指标卡、2D pydeck 散点地图。经 code review 后添加 @st.cache_data、空数据保护、文件缺失错误处理、数据驱动 RSRP 范围
6. **Task 6 — 3D 地图 + 图表 + 数据表**：pydeck ColumnLayer 3D 柱状图、频段柱状图 + 终端饼图双图并排、可展开数据表。经 code review 后修复 matplotlib 内存泄漏和硬编码颜色问题
7. **Task 7 — README 文档**：功能特性、数据说明、运行方法
8. **Task 8 — AI_PROMPTS 交互记录**：本文档

## 最终成果

```
project/
├── app.py                 # Streamlit 主程序 (~260 行)
├── test_app.py            # 单元测试 (20 个测试用例)
├── requirements.txt       # Python 依赖声明
├── README.md              # 项目说明与运行指南
├── AI_PROMPTS.md           # 本交互记录
├── venv/                  # Python 虚拟环境
├── Data/
│   └── signal_samples.csv # 输入数据（只读）
└── docs/
    └── superpowers/
        ├── specs/         # 设计说明书
        └── plans/         # 实施计划
```

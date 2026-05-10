# 5G 路测信号可视化看板 — 设计说明书

## 概述

基于 Streamlit 的 5G 路测信号可视化看板，读取 `Data/signal_samples.csv`，以交互地图和统计图表呈现 500 条模拟 5G 信号采样数据，支持侧边栏联动筛选。

## 数据源

- 文件：`Data/signal_samples.csv`
- 记录数：500 行
- 字段：Latitude, Longitude, CellID, Band (n28/n41/n78), RSRP_dBm (-120~-70), SINR_dB, TerminalType (Smartphone/CPE/IoT), Download_Mbps (13~999)
- 地理范围：上海市区 (~31.2°N, ~121.4°E)

## 技术栈

- **Streamlit**：Web 框架
- **pandas**：数据加载与过滤
- **pydeck**：2D 散点地图 + 3D 柱状地图（Mapbox 底图）
- **matplotlib**：柱状图 + 饼图
- **pytest**：单元测试

## UI 布局

### 侧边栏（左侧）

- 频段多选：n28 / n41 / n78（默认全选）
- RSRP 范围滑动条：-120 ~ -70 dBm（双端）
- 终端类型多选：Smartphone / CPE / IoT（默认全选）

所有筛选器联动更新主内容区全部组件。

### 主内容区（自上而下）

1. **大标题** + 4 个指标卡（基站数、平均 RSRP、平均 SINR、平均下载速率）
2. **2D 信号散点地图**（pydeck ScatterplotLayer）：点色按 RSRP 绿→黄→橙→红渐变
3. **3D 柱状地图**（pydeck ColumnLayer）：柱高=下载速率，柱色=RSRP
4. **双图并排**：频段分布柱状图 + 终端类型占比饼图
5. **原始数据表**：可展开/收起

## RSRP 色映射

四段线性渐变，RGB 插值：

| RSRP 范围 | 颜色 | RGB |
|-----------|------|------|
| >= -90 | 绿 | (46, 204, 64) |
| -90 ~ -100 | 绿→黄 | 线性插值 |
| -100 ~ -110 | 黄→橙→红 | 线性插值 |
| <= -110 | 红 | (183, 28, 28) |

关键节点 RGB：
- -70 dBm: (46, 204, 64) 绿
- -90 dBm: (255, 235, 59) 黄
- -100 dBm: (255, 152, 0) 橙
- -110 dBm: (244, 67, 54) 红
- -120 dBm: (183, 28, 28) 深红

## 3D 柱状图参数

- Layer：pydeck ColumnLayer
- 柱高：Download_Mbps（线性映射）
- 柱色：复用 RSRP 色映射
- 半径：50m
- 初始视角：俯仰 45°
- 光照：pydeck 默认光照

## 数据流

```
CSV 加载 → pandas DataFrame
                │
    侧边栏筛选器 ←─→ st.session_state
                │
        ┌───────┼───────┐
        ▼       ▼       ▼
     2D 地图  3D 地图  图表
```

筛选器变更 → DataFrame 过滤 → 所有组件自动重渲染（Streamlit 响应式）。

## 文件结构

```
project/
├── app.py                    # Streamlit 主程序
├── test_app.py               # 单元测试 (pytest)
├── requirements.txt          # 依赖声明
├── README.md                 # 项目说明
├── AI_PROMPTS.md             # 交互记录
├── Data/
│   └── signal_samples.csv    # 输入数据（只读）
└── docs/superpowers/specs/
    └── 2026-05-10-5g-drive-test-dashboard-design.md
```

## 测试策略

使用 pytest，测试范围：

- `load_data()` — 字段完整性、行数、类型校验
- `rsrp_to_color()` — 边界值、中间值、极值 RGB 输出
- `filter_dataframe()` — 不同筛选组合下输出行数正确

不测试 Streamlit UI 渲染逻辑（E2E 投入产出比低）。

# 5G 路测信号可视化看板 — 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建基于 Streamlit + pydeck 的 5G 路测信号可视化看板，支持 2D/3D 地图交互和侧边栏联动筛选。

**Architecture:** 单文件 Streamlit 应用 `app.py`，纯函数式核心逻辑（数据加载、色映射、筛选），pandas DataFrame 贯通全链路，pydeck 负责 2D/3D 地图，matplotlib 负责统计图表。

**Tech Stack:** Python 3.9+, Streamlit, pandas, pydeck, matplotlib, pytest

**Spec:** `docs/superpowers/specs/2026-05-10-5g-drive-test-dashboard-design.md`

---

## File Summary

| File | Responsibility |
|------|---------------|
| `project/requirements.txt` | 声明所有 Python 依赖 |
| `project/app.py` | Streamlit 主程序：数据加载、侧边栏、2D/3D 地图、图表、数据表 |
| `project/test_app.py` | 单元测试：load_data、rsrp_to_color、filter_dataframe |
| `project/README.md` | 项目说明与运行指南 |
| `project/AI_PROMPTS.md` | 人机交互记录 |

---

### Task 1: 项目依赖声明

**Files:**
- Create: `project/requirements.txt`

- [ ] **Step 1: 写入 requirements.txt**

```text
streamlit>=1.28.0
pandas>=2.0.0
pydeck>=0.8.0
matplotlib>=3.7.0
pytest>=7.4.0
```

- [ ] **Step 2: 安装依赖验证**

Run: `pip install -r project/requirements.txt`
Expected: 所有包成功安装，无版本冲突。

- [ ] **Step 3: Commit**

```bash
git add project/requirements.txt
git commit -m "chore: add project dependencies"
```

---

### Task 2: 数据加载函数 + 测试

**Files:**
- Create: `project/app.py`（初始骨架）
- Create: `project/test_app.py`

- [ ] **Step 1: 编写测试 — test_load_data**

```python
import pandas as pd
import pytest
from app import load_data


def test_load_data_columns():
    """load_data returns DataFrame with all 8 required columns."""
    df = load_data("Data/signal_samples.csv")
    expected_cols = {
        "Latitude", "Longitude", "CellID", "Band",
        "RSRP_dBm", "SINR_dB", "TerminalType", "Download_Mbps",
    }
    assert expected_cols.issubset(set(df.columns))


def test_load_data_row_count():
    """load_data loads 500 data rows."""
    df = load_data("Data/signal_samples.csv")
    assert len(df) == 500


def test_load_data_adds_color_column():
    """load_data adds a 'color' column with RGB tuples."""
    df = load_data("Data/signal_samples.csv")
    assert "color" in df.columns
    assert isinstance(df["color"].iloc[0], tuple)
    assert len(df["color"].iloc[0]) == 3


def test_load_data_missing_file_raises():
    """load_data raises FileNotFoundError for nonexistent file."""
    with pytest.raises(FileNotFoundError):
        load_data("nonexistent.csv")


def test_load_data_band_values():
    """load_data returns valid Band values: n28, n41, n78."""
    df = load_data("Data/signal_samples.csv")
    valid_bands = {"n28", "n41", "n78"}
    assert set(df["Band"].unique()).issubset(valid_bands)
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd project && python -m pytest test_app.py -v`
Expected: 全部 5 条 FAIL — `app` 模块中无 `load_data` 函数。

- [ ] **Step 3: 编写 load_data 实现**

```python
import pandas as pd


def rsrp_to_color(rsrp):
    """Map RSRP value (dBm) to an RGB color tuple via 5-point gradient.

    Breakpoints: -120 (deep red) -> -110 (red) -> -100 (orange) ->
                 -90 (yellow) -> -70 (green)
    """
    breakpoints = [-120, -110, -100, -90, -70]
    colors = [
        (183, 28, 28),   # -120: dark red
        (244, 67, 54),   # -110: red
        (255, 152, 0),   # -100: orange
        (255, 235, 59),  # -90:  yellow
        (46, 204, 64),   # -70:  green
    ]

    if rsrp <= breakpoints[0]:
        return colors[0]
    if rsrp >= breakpoints[-1]:
        return colors[-1]

    for i in range(len(breakpoints) - 1):
        if breakpoints[i] <= rsrp <= breakpoints[i + 1]:
            t = (rsrp - breakpoints[i]) / (breakpoints[i + 1] - breakpoints[i])
            r = int(colors[i][0] + t * (colors[i + 1][0] - colors[i][0]))
            g = int(colors[i][1] + t * (colors[i + 1][1] - colors[i][1]))
            b = int(colors[i][2] + t * (colors[i + 1][2] - colors[i][2]))
            return (r, g, b)

    return colors[-1]


def load_data(filepath):
    """Load signal_samples.csv and return DataFrame with computed color column.

    Args:
        filepath: Path to the CSV file.

    Returns:
        DataFrame with original columns plus a 'color' column (R, G, B) tuples.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If any required column is missing.
    """
    df = pd.read_csv(filepath)

    required_cols = [
        "Latitude", "Longitude", "CellID", "Band",
        "RSRP_dBm", "SINR_dB", "TerminalType", "Download_Mbps",
    ]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["color"] = df["RSRP_dBm"].apply(rsrp_to_color)
    return df
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd project && python -m pytest test_app.py -v`
Expected: 5 passed.

- [ ] **Step 5: Commit**

```bash
git add project/app.py project/test_app.py
git commit -m "feat: add load_data with RSRP color mapping"
```

---

### Task 3: RSRP 色映射独立测试

**Files:**
- Modify: `project/test_app.py`（追加测试）

- [ ] **Step 1: 追加 rsrp_to_color 测试用例**

```python
from app import rsrp_to_color


def test_rsrp_to_color_green_for_good_signal():
    """RSRP >= -70 returns green (46, 204, 64)."""
    assert rsrp_to_color(-70) == (46, 204, 64)
    assert rsrp_to_color(-65) == (46, 204, 64)


def test_rsrp_to_color_yellow_at_minus_90():
    """RSRP == -90 returns yellow (255, 235, 59)."""
    assert rsrp_to_color(-90) == (255, 235, 59)


def test_rsrp_to_color_orange_at_minus_100():
    """RSRP == -100 returns orange (255, 152, 0)."""
    assert rsrp_to_color(-100) == (255, 152, 0)


def test_rsrp_to_color_red_at_minus_110():
    """RSRP == -110 returns red (244, 67, 54)."""
    assert rsrp_to_color(-110) == (244, 67, 54)


def test_rsrp_to_color_deep_red_for_bad_signal():
    """RSRP <= -120 returns deep red (183, 28, 28)."""
    assert rsrp_to_color(-120) == (183, 28, 28)
    assert rsrp_to_color(-130) == (183, 28, 28)


def test_rsrp_to_color_interpolated_midpoint():
    """RSRP at -95 (midpoint of -100 to -90) returns interpolated color."""
    result = rsrp_to_color(-95)
    assert result == (239, 193, 29)


def test_rsrp_to_color_returns_tuple():
    """rsrp_to_color always returns a 3-tuple of ints."""
    for rsrp in [-75, -85, -95, -105, -115]:
        result = rsrp_to_color(rsrp)
        assert isinstance(result, tuple)
        assert len(result) == 3
        assert all(isinstance(c, int) for c in result)
```

- [ ] **Step 2: 运行测试验证全部通过**

Run: `cd project && python -m pytest test_app.py -v`
Expected: 12 passed（5 条旧 + 7 条新）。

- [ ] **Step 3: Commit**

```bash
git add project/test_app.py
git commit -m "test: add rsrp_to_color boundary and interpolation tests"
```

---

### Task 4: 数据筛选函数 + 测试

**Files:**
- Modify: `project/app.py`（追加 filter_dataframe）
- Modify: `project/test_app.py`（追加测试）

- [ ] **Step 1: 编写 filter_dataframe 测试**

```python
from app import filter_dataframe


class TestFilterDataframe:
    @pytest.fixture
    def sample_df(self):
        return pd.DataFrame({
            "Latitude":  [31.20, 31.21, 31.22, 31.23, 31.24],
            "Longitude": [121.48, 121.49, 121.50, 121.51, 121.52],
            "CellID":    [1926, 1457, 1941, 1200, 1767],
            "Band":      ["n28", "n41", "n78", "n28", "n41"],
            "RSRP_dBm":  [-94.94, -105.47, -82.27, -79.18, -114.07],
            "SINR_dB":   [5.44, 20.67, 18.28, 27.56, 8.69],
            "TerminalType": ["Smartphone", "CPE", "Smartphone", "IoT", "CPE"],
            "Download_Mbps": [138.21, 837.84, 36.23, 482.91, 534.88],
        })

    def test_filter_single_band(self, sample_df):
        result = filter_dataframe(sample_df, bands=["n28"], rsrp_range=(-120, -70),
                                  terminal_types=["Smartphone", "CPE", "IoT"])
        assert len(result) == 2
        assert all(result["Band"] == "n28")

    def test_filter_rsrp_range(self, sample_df):
        result = filter_dataframe(sample_df, bands=["n28", "n41", "n78"],
                                  rsrp_range=(-100, -80),
                                  terminal_types=["Smartphone", "CPE", "IoT"])
        assert all(result["RSRP_dBm"] >= -100)
        assert all(result["RSRP_dBm"] <= -80)

    def test_filter_terminal_type(self, sample_df):
        result = filter_dataframe(sample_df, bands=["n28", "n41", "n78"],
                                  rsrp_range=(-120, -70),
                                  terminal_types=["CPE"])
        assert len(result) == 2
        assert all(result["TerminalType"] == "CPE")

    def test_filter_combined(self, sample_df):
        result = filter_dataframe(sample_df, bands=["n28"],
                                  rsrp_range=(-95, -80),
                                  terminal_types=["Smartphone"])
        assert len(result) == 1

    def test_filter_empty_result(self, sample_df):
        result = filter_dataframe(sample_df, bands=["n78"],
                                  rsrp_range=(-120, -70),
                                  terminal_types=["CPE"])
        assert len(result) == 0
```

- [ ] **Step 2: 运行测试验证失败**

Run: `cd project && python -m pytest test_app.py::TestFilterDataframe -v`
Expected: 5 FAIL — `filter_dataframe` 未定义。

- [ ] **Step 3: 编写 filter_dataframe 实现**

在 `app.py` 末尾追加：

```python
def filter_dataframe(df, bands, rsrp_range, terminal_types):
    """Filter DataFrame by Band list, RSRP dBm range, and TerminalType list.

    Args:
        df: pandas DataFrame with columns Band, RSRP_dBm, TerminalType.
        bands: List of band strings to include.
        rsrp_range: (min_dbm, max_dbm) tuple.
        terminal_types: List of terminal type strings to include.

    Returns:
        Filtered DataFrame.
    """
    mask = (
        df["Band"].isin(bands)
        & (df["RSRP_dBm"] >= rsrp_range[0])
        & (df["RSRP_dBm"] <= rsrp_range[1])
        & df["TerminalType"].isin(terminal_types)
    )
    return df[mask].copy()
```

- [ ] **Step 4: 运行测试验证通过**

Run: `cd project && python -m pytest test_app.py -v`
Expected: 17 passed（12 + 5）。

- [ ] **Step 5: Commit**

```bash
git add project/app.py project/test_app.py
git commit -m "feat: add filter_dataframe with combined filter tests"
```

---

### Task 5: Streamlit 主界面 — 侧边栏、指标卡、2D 地图

**Files:**
- Modify: `project/app.py`（补全 Streamlit UI）

- [ ] **Step 1: 编写 Streamlit 页面骨架**

在 `app.py` 顶部追加 Streamlit import 和页面配置，底部追加 main 函数：

```python
import pandas as pd
import streamlit as st
import pydeck as pdk
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="5G 信号可视化看板",
    page_icon="📡",
    layout="wide",
)


def rsrp_to_color(rsrp):
    # (same as before, unmodified)
    ...


def load_data(filepath):
    # (same as before, unmodified)
    ...


def filter_dataframe(df, bands, rsrp_range, terminal_types):
    # (same as before, unmodified)
    ...


def main():
    # Load data
    df = load_data("Data/signal_samples.csv")

    # ---- Sidebar ----
    st.sidebar.markdown("## 🔍 数据筛选")

    all_bands = sorted(df["Band"].unique())
    selected_bands = st.sidebar.multiselect(
        "频段 Band",
        options=all_bands,
        default=all_bands,
    )

    rsrp_min, rsrp_max = st.sidebar.slider(
        "RSRP 范围 (dBm)",
        min_value=-120,
        max_value=-70,
        value=(-110, -85),
        step=1,
    )

    all_terminals = sorted(df["TerminalType"].unique())
    selected_terminals = st.sidebar.multiselect(
        "终端类型",
        options=all_terminals,
        default=all_terminals,
    )

    # Filter data
    filtered_df = filter_dataframe(df, selected_bands, (rsrp_min, rsrp_max), selected_terminals)
    st.sidebar.caption(f"当前筛选结果: {len(filtered_df)} 条记录")

    # ---- Main Content ----
    st.title("📡 5G 路测信号可视化看板")

    # Metric cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("基站数", f"{len(filtered_df)}")
    with col2:
        st.metric("平均 RSRP", f"{filtered_df['RSRP_dBm'].mean():.1f} dBm")
    with col3:
        st.metric("平均 SINR", f"{filtered_df['SINR_dB'].mean():.1f} dB")
    with col4:
        st.metric("平均下载速率", f"{filtered_df['Download_Mbps'].mean():.0f} Mbps")

    # ---- 2D Scatter Map ----
    st.subheader("📍 信号散点地图 (2D)")
    st.caption("颜色: 绿 (强) → 黄 → 橙 → 红 (弱) — 按 RSRP 信号强度着色")

    scatter_layer = pdk.Layer(
        "ScatterplotLayer",
        data=filtered_df,
        get_position=["Longitude", "Latitude"],
        get_fill_color="color",
        get_radius=60,
        pickable=True,
        opacity=0.8,
    )

    center_lat = filtered_df["Latitude"].mean()
    center_lon = filtered_df["Longitude"].mean()

    st.pydeck_chart(pdk.Deck(
        layers=[scatter_layer],
        initial_view_state=pdk.ViewState(
            latitude=center_lat,
            longitude=center_lon,
            zoom=11.5,
            pitch=0,
        ),
        tooltip={"text": "Cell {CellID}\nRSRP: {RSRP_dBm} dBm\nSINR: {SINR_dB} dB\n速率: {Download_Mbps} Mbps"},
        map_style="light",
    ))


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 启动 Streamlit 验证**

Run: `cd project && streamlit run app.py`
验证内容：
1. 浏览器打开显示的 URL
2. 大标题 "📡 5G 路测信号可视化看板" 可见
3. 4 个指标卡显示正常数值
4. 2D 地图上有彩色散点，悬停显示 tooltip
5. 侧边栏多选 Band、拖动 RSRP 滑块 → 地图和指标实时更新

- [ ] **Step 3: Commit**

```bash
git add project/app.py
git commit -m "feat: add Streamlit UI with sidebar filters and 2D map"
```

---

### Task 6: 3D 柱状地图、统计图表、数据表

**Files:**
- Modify: `project/app.py`（追加 3D 地图、图表、数据表代码）

- [ ] **Step 1: 在 main() 的 2D 地图代码后追加 3D 地图 + 图表 + 数据表**

```python
    # ---- 3D Column Map ----
    st.subheader("🏗️ 信号 3D 柱状地图")
    st.caption("柱高: 下载速率 (Mbps) | 柱色: RSRP 信号强度")

    column_layer = pdk.Layer(
        "ColumnLayer",
        data=filtered_df,
        get_position=["Longitude", "Latitude"],
        get_elevation="Download_Mbps",
        elevation_scale=3,
        radius=80,
        get_fill_color="color",
        pickable=True,
        auto_highlight=True,
        extruded=True,
        coverage=0.8,
    )

    st.pydeck_chart(pdk.Deck(
        layers=[column_layer],
        initial_view_state=pdk.ViewState(
            latitude=center_lat,
            longitude=center_lon,
            zoom=11.5,
            pitch=45,
        ),
        tooltip={"text": "Cell {CellID}\n速率: {Download_Mbps} Mbps\nRSRP: {RSRP_dBm} dBm"},
        map_style="light",
    ))

    # ---- Charts ----
    st.subheader("📊 数据统计")
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.caption("各频段基站数量")
        band_counts = filtered_df["Band"].value_counts().sort_index()
        fig1, ax1 = plt.subplots(figsize=(5, 3.5))
        colors_bar = {"n28": "#2ecc71", "n41": "#3498db", "n78": "#e74c3c"}
        band_counts.plot(
            kind="bar",
            ax=ax1,
            color=[colors_bar.get(b, "#999") for b in band_counts.index],
            edgecolor="white",
        )
        ax1.set_xlabel("频段")
        ax1.set_ylabel("基站数量")
        ax1.tick_params(axis="x", rotation=0)
        st.pyplot(fig1)

    with col_chart2:
        st.caption("终端类型占比")
        terminal_counts = filtered_df["TerminalType"].value_counts()
        fig2, ax2 = plt.subplots(figsize=(5, 3.5))
        colors_pie = ["#f39c12", "#9b59b6", "#1abc9c"]
        terminal_counts.plot(
            kind="pie",
            ax=ax2,
            autopct="%1.1f%%",
            colors=colors_pie,
            ylabel="",
        )
        st.pyplot(fig2)

    # ---- Data Table ----
    st.subheader("📋 原始数据")
    with st.expander("展开查看筛选后的数据表"):
        st.dataframe(
            filtered_df.drop(columns=["color"]),
            use_container_width=True,
            hide_index=True,
        )
```

- [ ] **Step 2: 启动 Streamlit 完整验证**

Run: `cd project && streamlit run app.py`
验证内容：
1. 2D 地图下方可见 3D 柱状地图（柱子"站起来"）
2. 3D 地图可旋转、缩放（按住 Ctrl/Cmd + 拖拽）
3. 双图并排：频段柱状图 + 终端饼图
4. "原始数据" 可展开数据表
5. 所有组件随侧边栏筛选联动更新

- [ ] **Step 3: 重新运行单元测试**

Run: `cd project && python -m pytest test_app.py -v`
Expected: 17 passed（引入 Streamlit UI 不破坏核心函数测试）。

- [ ] **Step 4: Commit**

```bash
git add project/app.py
git commit -m "feat: add 3D column map, charts, and data table"
```

---

### Task 7: 项目说明文档

**Files:**
- Create: `project/README.md`

- [ ] **Step 1: 编写 README.md**

```markdown
# 📡 5G 路测信号可视化看板

基于 Streamlit 的 5G 路测信号可视化仪表板，支持交互地图、3D 信号柱状图和实时数据筛选。

## 功能特性

- **信号散点地图**：2D 交互地图，按 RSRP 信号强度绿→黄→橙→红渐变着色
- **3D 信号柱状图**：柱子"站起来"，高度随下载速率变化，直观定位高速/低速区域
- **侧边栏联动筛选**：按频段、RSRP 范围、终端类型实时过滤，所有图表同步更新
- **统计图表**：各频段基站分布柱状图 + 终端类型占比饼图
- **指标总览**：基站数、平均 RSRP、平均 SINR、平均下载速率

## 数据说明

数据集 `Data/signal_samples.csv` 为 5G 模拟路测数据，包含 500 条采样点，覆盖上海市区。

| 字段 | 说明 |
|------|------|
| Latitude / Longitude | GPS 经纬度 |
| CellID | 小区 ID |
| Band | 频段 (n28, n41, n78) |
| RSRP_dBm | 参考信号接收功率 (-120 ~ -70 dBm) |
| SINR_dB | 信噪比 |
| TerminalType | 终端类型 (Smartphone, CPE, IoT) |
| Download_Mbps | 下载速率 (Mbps) |

## 运行方法

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动看板

```bash
cd project
streamlit run app.py
```

### 3. 运行测试

```bash
cd project
python -m pytest test_app.py -v
```

浏览器将自动打开 `http://localhost:8501`，即可与看板交互。

## 技术栈

- **Streamlit** — Web 应用框架
- **pydeck** — 高性能 WebGL 地图渲染
- **pandas** — 数据处理
- **matplotlib** — 统计图表
- **pytest** — 单元测试
```

- [ ] **Step 2: Commit**

```bash
git add project/README.md
git commit -m "docs: add README with feature overview and run instructions"
```

---

### Task 8: 交互记录文档

**Files:**
- Create: `project/AI_PROMPTS.md`

- [ ] **Step 1: 撰写 AI_PROMPTS.md**

记录本轮人机对话的交互摘要，内容应包括：

```markdown
# AI 交互记录 — 5G 路测信号可视化看板

> 记录日期: 2026-05-10
> 任务: 基于 Streamlit 构建 5G 路测信号数据可视化看板

## 需求确认
- [用户初始需求、任务清单的完整描述]
- 用户选择了方案 A（pydeck 全栈方案）
- ...

## 设计决策

| 决策点 | 选项 | 最终选择 | 原因 |
|--------|------|----------|------|
| 地图引擎 | st.map / pydeck / plotly | pydeck | 2D+3D 统一风格 |
| 中间值配色 | 黄色/渐变/连续 ⬆ | 黄橙渐变 | 行业习惯 |
| 3D 布局 | 同页下方 / Tab 页 | 同页下方 | 一页到底演示友好 |
| 统计图表 | 双图并排 / 单柱状 / 单饼 | 双图并排 | 信息密度刚好 |

## 实施记录
- [记录每个 Task 的完成时间和关键产出]
```

- [ ] **Step 2: Commit**

```bash
git add project/AI_PROMPTS.md
git commit -m "docs: add AI interaction log"
```

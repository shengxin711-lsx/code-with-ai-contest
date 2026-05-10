import streamlit as st
import pydeck as pdk
import matplotlib.pyplot as plt
import math
import pandas as pd


st.set_page_config(
    page_title="5G 信号可视化看板",
    page_icon="📡",
    layout="wide",
)


def rsrp_to_color(rsrp):
    """Map RSRP value (dBm) to an RGB color tuple via 5-point gradient.

    Breakpoints: -120 (deep red) -> -110 (red) -> -100 (orange) ->
                 -90 (yellow) -> -70 (green)
    """
    if rsrp is None or (isinstance(rsrp, float) and (pd.isna(rsrp) or math.isinf(rsrp))):
        return (128, 128, 128)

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
        if breakpoints[i] <= rsrp < breakpoints[i + 1]:
            t = (rsrp - breakpoints[i]) / (breakpoints[i + 1] - breakpoints[i])
            r = int(colors[i][0] + t * (colors[i + 1][0] - colors[i][0]))
            g = int(colors[i][1] + t * (colors[i + 1][1] - colors[i][1]))
            b = int(colors[i][2] + t * (colors[i + 1][2] - colors[i][2]))
            return (r, g, b)

    return colors[-1]


@st.cache_data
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


def filter_dataframe(df, bands, rsrp_range, terminal_types):
    """Filter DataFrame by Band list, RSRP dBm range, and TerminalType list.

    Args:
        df: pandas DataFrame with columns Band, RSRP_dBm, TerminalType.
        bands: List of band strings to include.
        rsrp_range: (min_dbm, max_dbm) tuple.
        terminal_types: List of terminal type strings to include.

    Returns:
        Filtered DataFrame.

    Raises:
        ValueError: If any required column is missing.
    """
    required = ["Band", "RSRP_dBm", "TerminalType"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns for filtering: {missing}")

    mask = (
        df["Band"].isin(bands)
        & (df["RSRP_dBm"] >= rsrp_range[0])
        & (df["RSRP_dBm"] <= rsrp_range[1])
        & df["TerminalType"].isin(terminal_types)
    )
    return df[mask].copy().reset_index(drop=True)


def main():
    try:
        df = load_data("Data/signal_samples.csv")
    except FileNotFoundError:
        st.error("❌ 数据文件未找到: Data/signal_samples.csv，请确认文件路径。")
        st.stop()

    # ---- Sidebar ----
    st.sidebar.markdown("## 🔍 数据筛选")

    all_bands = sorted(df["Band"].unique())
    selected_bands = st.sidebar.multiselect(
        "频段 Band",
        options=all_bands,
        default=all_bands,
    )

    data_rsrp_min = int(math.floor(df["RSRP_dBm"].min() / 5) * 5)
    data_rsrp_max = int(math.ceil(df["RSRP_dBm"].max() / 5) * 5)
    rsrp_min, rsrp_max = st.sidebar.slider(
        "RSRP 范围 (dBm)",
        min_value=data_rsrp_min,
        max_value=data_rsrp_max,
        value=(data_rsrp_min, data_rsrp_max),
        step=1,
    )

    all_terminals = sorted(df["TerminalType"].unique())
    selected_terminals = st.sidebar.multiselect(
        "终端类型",
        options=all_terminals,
        default=all_terminals,
    )

    filtered_df = filter_dataframe(df, selected_bands, (rsrp_min, rsrp_max), selected_terminals)
    if filtered_df.empty:
        st.warning("⚠️ 当前筛选条件下无数据，请调整筛选条件。")
        st.stop()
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
        bar_colors = [plt.cm.Set2.colors[i % len(plt.cm.Set2.colors)] for i in range(len(band_counts))]
        band_counts.plot(
            kind="bar",
            ax=ax1,
            color=bar_colors,
            edgecolor="white",
        )
        ax1.set_xlabel("频段")
        ax1.set_ylabel("基站数量")
        ax1.tick_params(axis="x", rotation=0)
        st.pyplot(fig1)
        plt.close(fig1)

    with col_chart2:
        st.caption("终端类型占比")
        terminal_counts = filtered_df["TerminalType"].value_counts()
        fig2, ax2 = plt.subplots(figsize=(5, 3.5))
        colors_pie = plt.cm.Set2.colors[:len(terminal_counts)]
        terminal_counts.plot(
            kind="pie",
            ax=ax2,
            autopct="%1.1f%%",
            colors=colors_pie,
            ylabel="",
        )
        st.pyplot(fig2)
        plt.close(fig2)

    # ---- Data Table ----
    st.subheader("📋 原始数据")
    with st.expander("展开查看筛选后的数据表"):
        st.dataframe(
            filtered_df.drop(columns=["color"]),
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()

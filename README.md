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
cd project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. 启动看板

```bash
source venv/bin/activate
streamlit run app.py
```

### 3. 运行测试

```bash
source venv/bin/activate
python -m pytest test_app.py -v
```

浏览器将自动打开 `http://localhost:8501`，即可与看板交互。

## 技术栈

- **Streamlit** — Web 应用框架
- **pydeck** — 高性能 WebGL 地图渲染
- **pandas** — 数据处理
- **matplotlib** — 统计图表
- **pytest** — 单元测试

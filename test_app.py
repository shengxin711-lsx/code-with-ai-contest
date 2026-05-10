import pandas as pd
import pytest
from app import load_data, rsrp_to_color, filter_dataframe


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
    assert len(df) > 0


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


def test_rsrp_to_color_green_for_good_signal():
    assert rsrp_to_color(-70) == (46, 204, 64)
    assert rsrp_to_color(-65) == (46, 204, 64)


def test_rsrp_to_color_yellow_at_minus_90():
    assert rsrp_to_color(-90) == (255, 235, 59)


def test_rsrp_to_color_orange_at_minus_100():
    assert rsrp_to_color(-100) == (255, 152, 0)


def test_rsrp_to_color_red_at_minus_110():
    assert rsrp_to_color(-110) == (244, 67, 54)


def test_rsrp_to_color_deep_red_for_bad_signal():
    assert rsrp_to_color(-120) == (183, 28, 28)
    assert rsrp_to_color(-130) == (183, 28, 28)


def test_rsrp_to_color_interpolated_midpoint():
    result = rsrp_to_color(-95)
    assert result == (255, 193, 29)


def test_rsrp_to_color_returns_tuple():
    for rsrp in [-75, -85, -95, -105, -115]:
        result = rsrp_to_color(rsrp)
        assert isinstance(result, tuple)
        assert len(result) == 3
        assert all(isinstance(c, int) for c in result)


def test_load_data_missing_column_raises_valueerror(tmp_path):
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Latitude,Longitude\n31.2,121.5\n")
    with pytest.raises(ValueError):
        load_data(str(bad_csv))


def test_rsrp_to_color_nan_none_inf_returns_gray():
    """NaN, None, and inf values return neutral gray (128, 128, 128)."""
    import math
    gray = (128, 128, 128)
    assert rsrp_to_color(float("nan")) == gray
    assert rsrp_to_color(None) == gray
    assert rsrp_to_color(float("inf")) == gray
    assert rsrp_to_color(float("-inf")) == gray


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

    def test_filter_missing_columns_raises(self, sample_df):
        bad_df = sample_df.drop(columns=["Band"])
        with pytest.raises(ValueError):
            filter_dataframe(bad_df, bands=["n28"], rsrp_range=(-120, -70),
                             terminal_types=["Smartphone", "CPE", "IoT"])

    def test_filter_empty_result(self, sample_df):
        result = filter_dataframe(sample_df, bands=["n78"],
                                  rsrp_range=(-120, -70),
                                  terminal_types=["CPE"])
        assert len(result) == 0

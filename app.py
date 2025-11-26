import math
from dataclasses import dataclass

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Độ chặt đất, cát hiện trường - TCVN 12791:2020",
    page_icon="🧱",
    layout="wide",
)


@dataclass
class RingSampler:
    """Đại diện cho dao đai dùng lấy mẫu nguyên dạng."""

    mode: str
    known_volume: float
    diameter_mm: float
    height_mm: float

    def volume_cm3(self) -> float:
        if self.mode == "Nhập thể tích đã hiệu chuẩn":
            return self.known_volume

        radius_cm = (self.diameter_mm / 10.0) / 2.0
        height_cm = self.height_mm / 10.0
        if radius_cm <= 0 or height_cm <= 0:
            return float("nan")
        return math.pi * radius_cm**2 * height_cm


@st.cache_data
def format_number(value: float, digits: int = 2) -> str:
    """Định dạng số theo kiểu Việt Nam."""
    if math.isnan(value):
        return "N/A"
    formatted = f"{value:,.{digits}f}"
    parts = formatted.split(".")
    if len(parts) == 2:
        integer_part = parts[0].replace(",", ".")
        decimal_part = parts[1]
        return f"{integer_part},{decimal_part}"
    return parts[0].replace(",", ".")


def compute_moisture_content(
    mode: str,
    known_moisture: float,
    mass_wet_sample: float,
    mass_dry_sample: float,
) -> float:
    """Tính độ ẩm của mẫu đất."""
    if mode == "Nhập trực tiếp":
        return known_moisture

    if mass_dry_sample <= 0:
        return float("nan")

    moisture_percent = (mass_wet_sample - mass_dry_sample) / mass_dry_sample * 100.0
    return moisture_percent


def compute_ring_results(
    volume_cm3: float,
    mass_ring_wet: float,
    mass_ring_empty: float,
    moisture_percent: float,
) -> dict[str, float]:
    """Các phép tính chính theo TCVN 12791:2020 (dao đai)."""
    mass_soil = mass_ring_wet - mass_ring_empty
    if volume_cm3 <= 0 or mass_soil <= 0:
        return {
            "mass_soil": float("nan"),
            "gamma_wet": float("nan"),
            "gamma_dry": float("nan"),
        }

    gamma_wet = mass_soil / volume_cm3
    moisture_ratio = moisture_percent / 100.0
    gamma_dry = gamma_wet / (1 + moisture_ratio) if gamma_wet > 0 else float("nan")
    return {
        "mass_soil": mass_soil,
        "gamma_wet": gamma_wet,
        "gamma_dry": gamma_dry,
    }


def main() -> None:
    st.title("Độ chặt đất, cát hiện trường (TCVN 12791:2020)")
    st.caption(
        "Ứng dụng hỗ trợ hiện trường xác định khối lượng thể tích "
        "tự nhiên và khô của đất và cát ngay tại hiện trường."
    )

    with st.sidebar:
        try:
            st.image("logo.png", use_container_width=True)
        except FileNotFoundError:
            st.warning("Không tìm thấy file logo.png")

        st.markdown(
            "<div style='text-align: center; margin-top: 10px; margin-bottom: 10px;'>"
            "<h4>CÔNG TY TỨ HỮU</h4>"
            "<p style='font-size: 0.9em; color: #666;'>MR Tuấn - 0946135156</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.divider()
        st.header("Ghi chú TCVN 12791:2020")
        st.markdown(
            "- Dao đai đường kính 50–100 mm, chiều cao 50–100 mm.\n"
            "- Lấy mẫu nguyên dạng, cân khối lượng dao đai có đất ngay tại hiện trường.\n"
            "- Độ ẩm xác định bằng sấy 105–110°C.\n"
            "- Đánh giá độ chặt qua γd so với γdmax (Proctor)."
        )

    st.subheader("1. Khối lượng thể tích khô yêu cầu (γdmax)")
    target_gamma = st.number_input(
        "Nhập γdmax từ thí nghiệm Proctor (g/cm³)",
        min_value=0.0,
        value=1.95,
        step=0.001,
        format="%.3f",
    )
    if target_gamma > 0:
        st.info(f"Giá trị tham chiếu: **{format_number(target_gamma, 3)}** g/cm³")

    st.divider()
    st.subheader("2. Thể tích dao đai")
    ring_mode = st.radio(
        "Chọn cách xác định thể tích V của dao đai",
        ("Nhập thể tích đã hiệu chuẩn", "Tính từ kích thước đo được"),
        horizontal=True,
    )

    if ring_mode == "Nhập thể tích đã hiệu chuẩn":
        known_volume = st.number_input(
            "Thể tích V (cm³)",
            min_value=0.0,
            value=1000.0,
            step=1.0,
        )
        diameter_mm = 0.0
        height_mm = 0.0
    else:
        col_ring = st.columns(2)
        diameter_mm = col_ring[0].number_input(
            "Đường kính trong dao đai (mm)",
            min_value=10.0,
            value=70.0,
            step=0.5,
        )
        height_mm = col_ring[1].number_input(
            "Chiều cao dao đai (mm)",
            min_value=10.0,
            value=70.0,
            step=0.5,
        )
        known_volume = 0.0

    sampler = RingSampler(ring_mode, known_volume, diameter_mm, height_mm)
    ring_volume = sampler.volume_cm3()

    if math.isnan(ring_volume) or ring_volume <= 0:
        st.error("Thông số dao đai chưa hợp lệ. Kiểm tra lại kích thước/ thể tích.")
        ring_volume = 0.0
    else:
        st.success(f"Thể tích dao đai V = {format_number(ring_volume, 1)} cm³")

    st.divider()
    st.subheader("3. Độ ẩm của mẫu")
    moisture_mode = st.radio(
        "Chọn cách nhập độ ẩm w",
        ("Nhập trực tiếp", "Tính từ mẫu sấy"),
        horizontal=True,
    )

    col_m1, col_m2 = st.columns(2)
    if moisture_mode == "Nhập trực tiếp":
        known_moisture = col_m1.number_input(
            "Độ ẩm w (%)",
            min_value=0.0,
            value=8.5,
            step=0.1,
        )
        moisture_percent = compute_moisture_content(
            moisture_mode, known_moisture, 0.0, 1.0
        )
    else:
        mass_wet_sample = col_m1.number_input(
            "Khối lượng hộp + mẫu ẩm (g)",
            min_value=0.0,
            value=520.0,
            step=0.1,
        )
        mass_dry_sample = col_m2.number_input(
            "Khối lượng hộp + mẫu khô (g)",
            min_value=0.0,
            value=480.0,
            step=0.1,
        )
        tare_mass = st.number_input(
            "Khối lượng hộp rỗng (g)",
            min_value=0.0,
            value=250.0,
            step=0.1,
        )
        net_wet = mass_wet_sample - tare_mass
        net_dry = mass_dry_sample - tare_mass
        moisture_percent = compute_moisture_content(
            moisture_mode, 0.0, net_wet, net_dry
        )

    if math.isnan(moisture_percent) or moisture_percent < 0:
        st.error("Không tính được độ ẩm – kiểm tra lại số liệu sấy.")
        moisture_percent = 0.0
    else:
        st.success(f"Độ ẩm w = {format_number(moisture_percent, 2)} %")

    st.divider()
    st.subheader("4. Cân khối lượng tại hiện trường")
    col_field1, col_field2 = st.columns(2)
    mass_ring_empty = col_field1.number_input(
        "Khối lượng dao đai rỗng (g)",
        min_value=0.0,
        value=1250.0,
        step=0.1,
    )
    mass_ring_wet = col_field2.number_input(
        "Khối lượng dao đai + đất ướt (g)",
        min_value=0.0,
        value=3250.0,
        step=0.1,
    )

    results = compute_ring_results(
        ring_volume,
        mass_ring_wet,
        mass_ring_empty,
        moisture_percent,
    )

    data = {
        "Thông số": [
            "Thể tích dao đai V (cm³)",
            "Khối lượng đất trong dao đai (g)",
            "Độ ẩm w (%)",
            "Khối lượng thể tích tự nhiên γ (g/cm³)",
            "Khối lượng thể tích khô γd (g/cm³)",
        ],
        "Giá trị": [
            format_number(ring_volume, 1),
            format_number(results["mass_soil"]),
            format_number(moisture_percent, 2),
            format_number(results["gamma_wet"], 3),
            format_number(results["gamma_dry"], 3),
        ],
    }
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if target_gamma > 0 and results["gamma_dry"] > 0:
        compaction_percent = results["gamma_dry"] / target_gamma * 100
        st.metric(
            "Độ chặt so với yêu cầu K (%)",
            format_number(compaction_percent, 1),
        )
    elif target_gamma > 0:
        st.info("Chưa đủ dữ liệu để đánh giá K = γd/γdmax.")

    st.caption(
        "Theo TCVN 12791:2020 – phương pháp dao đai: γ tính từ khối lượng đất nguyên dạng "
        "trong dao đai và độ ẩm xác định bằng sấy ở 105–110°C."
    )


if __name__ == "__main__":
    main()


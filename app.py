import pandas as pd
import streamlit as st
from pathlib import Path

# CSVファイルの読み込み
csv_path = Path(__file__).parent / "料金表.csv"
df = pd.read_csv(csv_path, encoding="utf-8-sig")

st.title("公民館利用料金シミュレーター")
st.write("利用条件を選択してください。")

# 利用施設の選択
facility = st.selectbox(
    "利用施設",
    df["利用施設"].unique()
)

# 料金区分の選択
mode = st.radio(
    "料金区分",
    ["時間単位", "固定料金"]
)

# 冷暖房の利用
air = st.checkbox("冷暖房設備を利用する")

# 選択された施設と料金区分のデータを抽出
data = df[
    (df["利用施設"] == facility) &
    (df["料金区分"] == mode)
]

# 料金の初期化
base_fee = 0
air_fee = 0

# 時間単位料金の場合
if mode == "時間単位":

    day_hours = st.number_input(
        "8:30～17:00の利用時間（時間）",
        min_value=0.0,
        max_value=8.5,
        step=0.5
    )

    night_hours = st.number_input(
        "17:00～21:00の利用時間（時間）",
        min_value=0.0,
        max_value=4.0,
        step=0.5
    )

    # 昼間と夜間の料金を取得
    day = data[data["開始時刻"] == "08:30"].iloc[0]
    night = data[data["開始時刻"] == "17:00"].iloc[0]

    # 基本使用料の計算
    base_fee = (
        day["基本使用料"] * day_hours +
        night["基本使用料"] * night_hours
    )

    # 冷暖房設備費の計算
    if air:
        air_fee = (
            day["冷暖房設備費"] * day_hours +
            night["冷暖房設備費"] * night_hours
        )

# 固定料金の場合
else:

    data = data.copy()

    data["時間帯"] = (
        data["開始時刻"] + "～" + data["終了時刻"]
    )

    time = st.selectbox(
        "利用時間帯",
        data["時間帯"].unique()
    )

    # 選択した時間帯の料金を取得
    result = data[data["時間帯"] == time].iloc[0]

    base_fee = result["基本使用料"]

    if air:
        air_fee = result["冷暖房設備費"]

# 合計料金
total = base_fee + air_fee

# 計算結果の表示
st.divider()
st.subheader("料金内訳")

st.write(f"基本使用料：{base_fee:,g} 円")
st.write(f"冷暖房設備費：{air_fee:,g} 円")

st.metric("合計利用料金", f"{total:,g} 円")
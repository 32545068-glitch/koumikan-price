
import pandas as pd
import streamlit as st
from pathlib import Path
import math

# CSVファイルの読み込み
csv_path = Path(__file__).parent / "料金表.csv"
df = pd.read_csv(csv_path, encoding="utf-8-sig")

# 余分な空白を削除
df.columns = df.columns.str.strip()

for col in ["施設種類", "利用施設", "料金区分", "開始時刻", "終了時刻"]:
    df[col] = df[col].astype(str).str.strip()

st.title("桃映地域施設利用料金シミュレーター")
st.write("利用条件を選択してください。")
st.caption("利用可能時間：8:30～21:00")

# 居住地域の選択
region = st.radio(
    "お住まいの地域",
    [
        "桃映地域内",
        "福知山市内（桃映地域外）",
        "福知山市外"
    ]
)

# 施設種類の選択
kind = st.radio(
    "利用する施設",
    ["公民館", "体育館"],
    horizontal=True
)

# 選択した施設のデータを抽出
data = df[df["施設種類"] == kind].copy()

# 料金の初期化
base_fee = 0
equipment_fee = 0

# ========================================
# 公民館の料金計算
# ========================================

if kind == "公民館":

    # 利用する部屋の選択
    facility = st.selectbox(
        "利用施設",
        data["利用施設"].unique()
    )

    # 利用料金方式の選択
    usage_type = st.radio(
        "利用料金方式",
        ["1時間ごとの利用", "時間帯固定の利用"]
    )

    if usage_type == "1時間ごとの利用":
        mode = "施設使用料1"
    else:
        mode = "施設使用料2"

    # 該当する料金データを抽出
    data = data[
        (data["利用施設"] == facility) &
        (data["料金区分"] == mode)
    ].copy()

    if data.empty:
        st.error("該当する料金データがありません。")
        st.stop()

    # ------------------------------------
    # 利用時間の選択
    # ------------------------------------

    if mode == "施設使用料1":

        day_hours = st.number_input(
            "8:30～17:00の利用時間（時間）",
            min_value=0.0,
            max_value=8.5,
            step=0.5,
            value=0.0
        )

        night_hours = st.number_input(
            "17:00～21:00の利用時間（時間）",
            min_value=0.0,
            max_value=4.0,
            step=0.5,
            value=0.0
        )

    else:

        # 開始時刻と終了時刻を結合
        data["時間帯"] = (
            data["開始時刻"] + "～" + data["終了時刻"]
        )

        time_options = data["時間帯"].unique().tolist()

        if len(time_options) != 3:
            st.error("料金表CSVの利用時間帯を確認してください。")
            st.stop()

        time = st.selectbox(
            "利用時間帯",
            options=time_options,
            key=f"time_{facility}"
        )

    # ------------------------------------
    # 追加利用オプション
    # ------------------------------------

    st.divider()
    st.markdown("**追加利用オプション**")

    # 冷暖房設備の利用
    equipment = st.checkbox(
        "冷暖房設備を利用する"
    )

    equipment_name = "冷暖房設備費"

    # 自治ルームと会議室2の同時利用
    double_room = False

    if facility in ["自治ルーム", "会議室2"]:

        double_room = st.checkbox(
            "自治ルームと会議室2を合わせて利用する"
        )

    # ------------------------------------
    # 施設使用料1（1時間ごとの利用）
    # ------------------------------------

    if mode == "施設使用料1":

        # 昼間と夜間の料金を取得
        day = data[data["開始時刻"] == "08:30"].iloc[0]
        night = data[data["開始時刻"] == "17:00"].iloc[0]

        # 基本使用料
        base_fee = (
            day["基本使用料"] * day_hours +
            night["基本使用料"] * night_hours
        )

        # 冷暖房設備費
        if equipment:

            equipment_fee = (
                day["設備使用料"] * day_hours +
                night["設備使用料"] * night_hours
            )

    # ------------------------------------
    # 施設使用料2（時間帯固定の利用）
    # ------------------------------------

    else:

        # 選択した時間帯の料金を取得
        result = data[data["時間帯"] == time].iloc[0]

        # 基本使用料
        base_fee = result["基本使用料"]

        # 冷暖房設備費
        if equipment:
            equipment_fee = result["設備使用料"]

    # 2部屋を同時に利用する場合
    if double_room:

        base_fee *= 2
        equipment_fee *= 2

    st.caption(
        "※自治ルームは地域団体（自治会、公民館）"
        "優先の部屋です。"
    )

# ========================================
# 体育館の料金計算
# ========================================

else:

    # 全面・半面の選択
    facility = st.radio(
        "使用区分",
        ["全面", "半面"]
    )

    # 利用時間の入力
    hours = st.number_input(
        "利用時間（時間）",
        min_value=0.5,
        max_value=12.5,
        step=0.5,
        value=1.0
    )

    # 利用時間を1時間単位に切り上げ
    billing_hours = math.ceil(hours)

    st.caption(
        f"料金計算上の利用時間：{billing_hours}時間"
    )

    # 追加利用オプション
    st.divider()
    st.markdown("**追加利用オプション**")

    # 照明設備の利用
    equipment = st.checkbox(
        "照明設備を利用する"
    )

    equipment_name = "照明使用料"

    # 該当する料金データを取得
    result = data[data["利用施設"] == facility].iloc[0]

    # 基本使用料
    base_fee = result["基本使用料"] * billing_hours

    # 照明使用料
    if equipment:

        equipment_fee = (
            result["設備使用料"] * billing_hours
        )

    # 福知山市外の利用者は料金が2倍
    if region == "福知山市外":

        base_fee *= 2
        equipment_fee *= 2

        st.info(
            "福知山市外のため、"
            "基本使用料と照明使用料が2倍になります。"
        )

# ========================================
# 桃映地域内の減免措置
# ========================================

discount = 0

if region == "桃映地域内":

    discount = base_fee
    base_fee = 0

# ========================================
# 消費税と合計料金の計算
# ========================================

subtotal = base_fee + equipment_fee

tax = math.floor(subtotal * 0.1)

total = subtotal + tax

# ========================================
# 計算結果の表示
# ========================================

st.divider()
st.subheader("料金内訳")

st.write(f"利用施設：{kind}")
st.write(f"使用区分：{facility}")

if kind == "公民館":
    st.write(f"利用料金方式：{usage_type}")

st.write(f"基本使用料：{base_fee:,g} 円")

if discount > 0:
    st.write(f"減免額：{discount:,g} 円")

st.write(f"{equipment_name}：{equipment_fee:,g} 円")
st.write(f"小計：{subtotal:,g} 円")
st.write(f"消費税（10%）：{tax:,g} 円")

st.divider()

st.metric(
    "合計利用料金",
    f"{total:,g} 円"
)

st.caption("※表示金額は概算です。")

if kind == "公民館":

    st.caption(
        "※電気製品の持ち込みによる"
        "追加使用料は含まれていません。"
    )


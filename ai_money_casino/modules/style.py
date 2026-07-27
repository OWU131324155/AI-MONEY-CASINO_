"""
黒 x 金 x ネオンのカジノ風デザインを適用するCSS。
st.markdown(..., unsafe_allow_html=True) で読み込む。
"""

CASINO_CSS = """
<style>
:root {
    --gold: #d4af37;
    --gold-bright: #f5d76e;
    --neon-pink: #ff2e63;
    --neon-green: #08f7a1;
    --bg-dark: #0b0b0f;
    --bg-panel: #14141c;
}

/* 全体背景 */
.stApp {
    background: radial-gradient(circle at 50% 0%, #1a1a24 0%, #0b0b0f 60%);
    color: #f2f2f2;
}

/* メインタイトル */
.casino-title {
    text-align: center;
    font-size: 2.6rem;
    font-weight: 900;
    letter-spacing: 4px;
    background: linear-gradient(90deg, var(--gold-bright), var(--gold), var(--gold-bright));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 25px rgba(212, 175, 55, 0.35);
    margin-bottom: 0px;
}

.casino-subtitle {
    text-align: center;
    color: #a9a9b8;
    letter-spacing: 2px;
    margin-top: 0px;
    margin-bottom: 1.2rem;
}

/* 資産表示パネル */
.money-panel {
    background: linear-gradient(145deg, #16161f, #1d1d29);
    border: 1px solid rgba(212, 175, 55, 0.5);
    border-radius: 18px;
    padding: 22px 28px;
    text-align: center;
    box-shadow: 0 0 30px rgba(212, 175, 55, 0.12), inset 0 0 20px rgba(0,0,0,0.4);
    margin-bottom: 1.2rem;
}

.money-label {
    color: var(--gold-bright);
    letter-spacing: 3px;
    font-size: 0.85rem;
    font-weight: 700;
}

.money-value {
    font-size: 2.8rem;
    font-weight: 900;
    color: #ffffff;
    text-shadow: 0 0 18px rgba(255,255,255,0.25);
    margin: 4px 0;
}

.money-delta-plus {
    color: var(--neon-green);
    font-weight: 700;
    text-shadow: 0 0 10px rgba(8, 247, 161, 0.5);
}

.money-delta-minus {
    color: var(--neon-pink);
    font-weight: 700;
    text-shadow: 0 0 10px rgba(255, 46, 99, 0.5);
}

/* カード型UI */
.casino-card {
    background: linear-gradient(160deg, #17171f, #1c1c27);
    border: 1px solid rgba(212, 175, 55, 0.25);
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.5);
}

.room-badge {
    display: inline-block;
    background: rgba(212, 175, 55, 0.12);
    border: 1px solid var(--gold);
    color: var(--gold-bright);
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 0.8rem;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

/* ボタン(ネオン風) */
div.stButton > button {
    background: linear-gradient(90deg, #d4af37, #f5d76e);
    color: #0b0b0f;
    font-weight: 800;
    letter-spacing: 1px;
    border: none;
    border-radius: 10px;
    padding: 0.55rem 1.2rem;
    box-shadow: 0 0 16px rgba(212, 175, 55, 0.45);
    transition: all 0.15s ease-in-out;
}
div.stButton > button:hover {
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 0 26px rgba(245, 215, 110, 0.75);
}
div.stButton > button:active {
    transform: translateY(0px) scale(0.99);
}

/* サイドバー */
section[data-testid="stSidebar"] {
    background: #0e0e14;
    border-right: 1px solid rgba(212, 175, 55, 0.25);
}

/* AIコメント吹き出し */
.ai-comment-box {
    background: linear-gradient(145deg, #1a1420, #221a2b);
    border-left: 4px solid var(--neon-pink);
    border-radius: 12px;
    padding: 16px 18px;
    color: #f2e9ff;
    line-height: 1.7;
}

.event-box {
    background: linear-gradient(145deg, #101d1a, #14251f);
    border-left: 4px solid var(--neon-green);
    border-radius: 12px;
    padding: 16px 18px;
    color: #ecfff6;
    line-height: 1.7;
}

.slot-symbol {
    font-size: 3.2rem;
    text-align: center;
}

.bankrupt-banner {
    text-align: center;
    color: var(--neon-pink);
    font-size: 2.2rem;
    font-weight: 900;
    text-shadow: 0 0 25px rgba(255, 46, 99, 0.6);
    letter-spacing: 3px;
}
</style>
"""


def inject_css():
    import streamlit as st

    st.markdown(CASINO_CSS, unsafe_allow_html=True)


def money_panel(money: int, delta: int | None = None):
    """現在資産を大きく表示するパネルのHTMLを返す。"""
    import streamlit as st

    delta_html = ""
    if delta is not None and delta != 0:
        cls = "money-delta-plus" if delta > 0 else "money-delta-minus"
        sign = "+" if delta > 0 else ""
        delta_html = f'<div class="{cls}">{sign}{delta:,}円</div>'

    st.markdown(
        f"""
        <div class="money-panel">
            <div class="money-label">💰 CURRENT MONEY</div>
            <div class="money-value">¥{money:,}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

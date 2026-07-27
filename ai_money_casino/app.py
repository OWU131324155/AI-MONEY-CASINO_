"""
AI MONEY CASINO
================
100万円から始める人生ギャンブルシミュレーター。

実行方法:
    streamlit run app.py

必要な設定 (.streamlit/secrets.toml):
    GEMINI_API_KEY = "your-api-key-here"
"""

import streamlit as st

from modules.state import (
    init_state,
    get_current_room,
    ROOMS,
    reset_game,
    get_stats,
)
from modules.style import inject_css, money_panel
from modules.games import (
    render_slot,
    render_roulette,
    render_dice,
    render_blackjack,
    render_gacha,
)
from modules.charts import (
    render_balance_chart,
    render_game_breakdown,
    render_stats_cards,
    render_history_table,
)
from modules.ai_features import analyze_player, generate_event, resolve_event_choice
from modules.state import apply_event_result

# ---------------------------------------------------------------------------
# 初期設定
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI MONEY CASINO",
    page_icon="🎰",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_state()
inject_css()

# ---------------------------------------------------------------------------
# ヘッダー
# ---------------------------------------------------------------------------
st.markdown('<div class="casino-title">🎰 AI MONEY CASINO</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="casino-subtitle">100万円から始める人生ギャンブルシミュレーター</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# サイドバー: ナビゲーション & ルーム情報
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 📋 MENU")
    page = st.radio(
        "ページを選択",
        ["🎮 ゲームで遊ぶ", "📊 データ分析", "🤖 AIギャンブル分析", "🎁 ランダムイベント"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    room = get_current_room()
    st.markdown(f"### 🏛️ 現在のルーム")
    st.markdown(f'<span class="room-badge">{room["name"]}</span>', unsafe_allow_html=True)
    st.caption(f"このルームの最大ベット額: {room['max_bet']:,}円")

    st.markdown("#### 🔓 ルーム解放条件")
    for r in ROOMS:
        mark = "✅" if st.session_state.money >= r["threshold"] else "🔒"
        st.caption(f"{mark} {r['name']}（{r['threshold']:,}円〜）")

    st.markdown("---")
    if st.button("🔄 最初からやり直す"):
        reset_game()
        st.rerun()

# ---------------------------------------------------------------------------
# 資産パネル(常に表示)
# ---------------------------------------------------------------------------
delta = None
if len(st.session_state.balance_history) >= 2:
    delta = (
        st.session_state.balance_history[-1]["money"]
        - st.session_state.balance_history[-2]["money"]
    )
money_panel(st.session_state.money, delta)

# ---------------------------------------------------------------------------
# 破産画面
# ---------------------------------------------------------------------------
if st.session_state.bankrupt:
    st.markdown('<div class="bankrupt-banner">💥 BANKRUPT 💥</div>', unsafe_allow_html=True)
    st.markdown("### あなたは資産をすべて失いました…")

    stats = get_stats()
    if st.session_state.last_analysis is None:
        with st.spinner("AIが最後の分析をしています…"):
            st.session_state.last_analysis = analyze_player(stats, st.session_state.game_log, bankrupt=True)

    st.markdown(
        f'<div class="ai-comment-box">🤖 <b>AIディーラーからの最終分析</b><br><br>{st.session_state.last_analysis}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("### 📊 最終成績")
    render_stats_cards()
    render_balance_chart()

    st.markdown("")
    if st.button("🔄 もう一度挑戦する", key="bankrupt_retry"):
        reset_game()
        st.rerun()

    st.stop()

# ---------------------------------------------------------------------------
# ページ: ゲームで遊ぶ
# ---------------------------------------------------------------------------
if page == "🎮 ゲームで遊ぶ":
    game_tabs = st.tabs(["🎰 スロット", "🎡 ルーレット", "🎲 サイコロ", "🃏 ブラックジャック", "🎁 ガチャ"])

    with game_tabs[0]:
        st.markdown('<div class="casino-card">', unsafe_allow_html=True)
        render_slot()
        st.markdown("</div>", unsafe_allow_html=True)

    with game_tabs[1]:
        st.markdown('<div class="casino-card">', unsafe_allow_html=True)
        render_roulette()
        st.markdown("</div>", unsafe_allow_html=True)

    with game_tabs[2]:
        st.markdown('<div class="casino-card">', unsafe_allow_html=True)
        render_dice()
        st.markdown("</div>", unsafe_allow_html=True)

    with game_tabs[3]:
        st.markdown('<div class="casino-card">', unsafe_allow_html=True)
        render_blackjack()
        st.markdown("</div>", unsafe_allow_html=True)

    with game_tabs[4]:
        st.markdown('<div class="casino-card">', unsafe_allow_html=True)
        render_gacha()
        st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# ページ: データ分析
# ---------------------------------------------------------------------------
elif page == "📊 データ分析":
    st.markdown("## 📊 プレイデータ分析")

    render_stats_cards()

    st.markdown("### 📈 資産推移")
    render_balance_chart()

    st.markdown("### 🎮 ゲーム別収支")
    render_game_breakdown()

    st.markdown("### 📜 プレイ履歴")
    render_history_table()

# ---------------------------------------------------------------------------
# ページ: AIギャンブル分析
# ---------------------------------------------------------------------------
elif page == "🤖 AIギャンブル分析":
    st.markdown("## 🤖 AIギャンブル分析")
    st.caption("あなたのプレイ履歴をAIが分析し、賭け方の傾向をコメントします。")

    if st.button("🔍 AIに分析してもらう"):
        stats = get_stats()
        with st.spinner("AIが分析中…"):
            comment = analyze_player(stats, st.session_state.game_log, bankrupt=False)
        st.session_state.last_analysis = comment

    if st.session_state.last_analysis:
        st.markdown(
            f'<div class="ai-comment-box">🤖 <b>AIディーラーのコメント</b><br><br>{st.session_state.last_analysis}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.info("ボタンを押すとAIが分析コメントを生成します。")

    st.markdown("### 📊 現在の統計")
    render_stats_cards()

# ---------------------------------------------------------------------------
# ページ: ランダムイベント
# ---------------------------------------------------------------------------
elif page == "🎁 ランダムイベント":
    st.markdown("## 🎁 AIランダムイベント")
    st.caption("AIが生成する予想外の出来事に遭遇します。選択によって資産が変化します。")

    if st.session_state.pending_event is None:
        if st.button("🎲 イベントを発生させる"):
            with st.spinner("AIがシナリオを生成中…"):
                st.session_state.pending_event = generate_event()
            st.rerun()
    else:
        ev = st.session_state.pending_event
        st.markdown(
            f'''
            <div class="event-box">
                <b>📢 {ev["title"]}</b><br><br>
                {ev["description"]}
            </div>
            ''',
            unsafe_allow_html=True,
        )

        st.markdown("")
        col_a, col_b = st.columns(2)
        if col_a.button(f'A. {ev["option_a"]}', key="event_a"):
            amount = resolve_event_choice("A")
            apply_event_result(ev["title"], ev["option_a"], amount)
            st.session_state.pending_event = None
            if amount >= 0:
                st.success(f"結果: +{amount:,}円")
            else:
                st.error(f"結果: {amount:,}円")
            st.rerun()

        if col_b.button(f'B. {ev["option_b"]}', key="event_b"):
            amount = resolve_event_choice("B")
            apply_event_result(ev["title"], ev["option_b"], amount)
            st.session_state.pending_event = None
            if amount >= 0:
                st.success(f"結果: +{amount:,}円")
            else:
                st.error(f"結果: {amount:,}円")
            st.rerun()

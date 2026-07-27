"""
資産推移グラフ・ゲーム別収支などの可視化。
Altairを使い、カジノのダークテーマに合わせた配色にする。
"""

import pandas as pd
import altair as alt
import streamlit as st

from modules.state import get_stats


def render_balance_chart():
    """資産推移の折れ線グラフを表示する。"""
    df = pd.DataFrame(st.session_state.balance_history)
    if len(df) < 2:
        st.info("プレイするとここに資産推移グラフが表示されます。")
        return

    chart = (
        alt.Chart(df)
        .mark_line(color="#f5d76e", strokeWidth=3, point=alt.OverlayMarkDef(color="#d4af37"))
        .encode(
            x=alt.X("day:Q", title="プレイ回数"),
            y=alt.Y("money:Q", title="資産(円)", scale=alt.Scale(zero=False)),
            tooltip=[alt.Tooltip("day:Q", title="回数"), alt.Tooltip("money:Q", title="資産", format=",")],
        )
        .properties(height=280, background="transparent")
        .configure_axis(gridColor="#2a2a35", labelColor="#cfcfcf", titleColor="#cfcfcf")
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)


def render_game_breakdown():
    """ゲーム別収支の棒グラフを表示する。"""
    stats = get_stats()
    per_game = stats["per_game"]
    if not per_game:
        st.info("まだゲームのプレイ履歴がありません。")
        return

    df = pd.DataFrame(
        [{"game": k, "net": v} for k, v in per_game.items()]
    )
    df["color"] = df["net"].apply(lambda x: "#08f7a1" if x >= 0 else "#ff2e63")

    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("game:N", title="ゲーム", sort="-y"),
            y=alt.Y("net:Q", title="収支(円)"),
            color=alt.Color("color:N", scale=None, legend=None),
            tooltip=[alt.Tooltip("game:N", title="ゲーム"), alt.Tooltip("net:Q", title="収支", format="+,")],
        )
        .properties(height=280, background="transparent")
        .configure_axis(gridColor="#2a2a35", labelColor="#cfcfcf", titleColor="#cfcfcf")
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)


def render_stats_cards():
    """勝率・最大利益・最大損失・プレイ回数をカードで表示する。"""
    stats = get_stats()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("プレイ回数", f"{stats['total_plays']}回")
    c2.metric("勝率", f"{stats['win_rate']:.1f}%")
    c3.metric("最大利益", f"+{stats['max_profit']:,}円")
    c4.metric("最大損失", f"{stats['max_loss']:,}円")


def render_history_table():
    """プレイ履歴を表形式で表示する。"""
    log = st.session_state.game_log
    if not log:
        st.info("プレイ履歴はまだありません。")
        return

    df = pd.DataFrame(log[::-1])  # 新しい順
    df = df.rename(
        columns={
            "day": "回数",
            "game": "ゲーム",
            "bet": "賭け金",
            "payout": "払戻",
            "net": "損益",
            "balance": "資産残高",
            "detail": "詳細",
        }
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

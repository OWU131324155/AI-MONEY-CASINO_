"""
資産・プレイ履歴などのセッション状態を管理するモジュール。
Streamlitの st.session_state をラップして、他のモジュールから
簡単に「資金を増減する」「履歴に記録する」ができるようにする。
"""

import streamlit as st

INITIAL_MONEY = 1_000_000  # 開始資金：100万円

# 資産に応じて解放されるルーム(部屋)の定義
ROOMS = [
    {"name": "初心者ルーム", "threshold": 0, "max_bet": 100_000},
    {"name": "VIPルーム", "threshold": 2_000_000, "max_bet": 500_000},
    {"name": "高額ギャンブルルーム", "threshold": 5_000_000, "max_bet": 2_000_000},
]


def init_state():
    """アプリ起動時に一度だけ呼び出し、必要なセッション変数を初期化する。"""
    if "initialized" in st.session_state:
        return

    st.session_state.initialized = True
    st.session_state.money = INITIAL_MONEY
    st.session_state.day = 0  # プレイ回数(ターン)。グラフのX軸に使う
    st.session_state.bankrupt = False

    # 資産推移(折れ線グラフ用)
    st.session_state.balance_history = [
        {"day": 0, "money": INITIAL_MONEY}
    ]

    # 1プレイごとの詳細ログ(表・集計用)
    st.session_state.game_log = []  # list[dict]

    # AIランダムイベント関連
    st.session_state.pending_event = None  # 現在提示中のイベント
    st.session_state.event_history = []

    # AI分析コメントのキャッシュ
    st.session_state.last_analysis = None

    # 最高到達資産(実績表示用)
    st.session_state.max_money = INITIAL_MONEY


def get_current_room():
    """現在の資産に応じて解放されているルームを返す。"""
    current = ROOMS[0]
    for room in ROOMS:
        if st.session_state.money >= room["threshold"]:
            current = room
    return current


def apply_result(game_name: str, bet: int, payout: int, detail: str = ""):
    """
    ゲーム結果を資産・履歴に反映する共通関数。

    Parameters
    ----------
    game_name : ゲーム名 (例: "スロット")
    bet       : 賭け金
    payout    : 払い戻し額(0なら没収、bet*2なら倍返しなど)
    detail    : 結果の詳細説明(ログ表示用)
    """
    net = payout - bet
    st.session_state.money += net
    st.session_state.day += 1

    st.session_state.balance_history.append(
        {"day": st.session_state.day, "money": st.session_state.money}
    )

    st.session_state.game_log.append(
        {
            "day": st.session_state.day,
            "game": game_name,
            "bet": bet,
            "payout": payout,
            "net": net,
            "balance": st.session_state.money,
            "detail": detail,
        }
    )

    if st.session_state.money > st.session_state.max_money:
        st.session_state.max_money = st.session_state.money

    if st.session_state.money <= 0:
        st.session_state.money = 0
        st.session_state.bankrupt = True

    return net


def apply_event_result(event_title: str, choice: str, amount: int):
    """AIイベントの選択結果を資産・履歴に反映する。"""
    st.session_state.money += amount
    st.session_state.day += 1

    st.session_state.balance_history.append(
        {"day": st.session_state.day, "money": st.session_state.money}
    )

    st.session_state.game_log.append(
        {
            "day": st.session_state.day,
            "game": "AIイベント",
            "bet": 0,
            "payout": max(amount, 0),
            "net": amount,
            "balance": st.session_state.money,
            "detail": f"{event_title} / 選択: {choice}",
        }
    )

    if st.session_state.money > st.session_state.max_money:
        st.session_state.max_money = st.session_state.money

    if st.session_state.money <= 0:
        st.session_state.money = 0
        st.session_state.bankrupt = True


def reset_game():
    """ゲームを最初からやり直す。"""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_state()


def get_stats():
    """勝率・最大利益・最大損失などの集計値を計算して返す。"""
    log = st.session_state.game_log
    bets_only = [g for g in log if g["game"] != "AIイベント"]

    total_plays = len(bets_only)
    wins = len([g for g in bets_only if g["net"] > 0])
    win_rate = (wins / total_plays * 100) if total_plays > 0 else 0.0

    max_profit = max([g["net"] for g in log], default=0)
    max_loss = min([g["net"] for g in log], default=0)

    avg_bet = (
        sum(g["bet"] for g in bets_only) / total_plays if total_plays > 0 else 0
    )

    # ゲーム別収支
    per_game = {}
    for g in bets_only:
        per_game.setdefault(g["game"], 0)
        per_game[g["game"]] += g["net"]

    return {
        "total_plays": total_plays,
        "win_rate": win_rate,
        "max_profit": max_profit,
        "max_loss": max_loss,
        "avg_bet": avg_bet,
        "per_game": per_game,
    }

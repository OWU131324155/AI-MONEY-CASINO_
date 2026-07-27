"""
ミニゲーム本体(スロット・ルーレット・サイコロ・ブラックジャック・ガチャ)。
各関数は「賭け金の入力 → 実行ボタン → 結果表示 → 資産反映」までを
まとめて描画する。
"""

import random
import streamlit as st

from modules.state import apply_result, get_current_room


def _bet_input(key: str, max_bet_default: int = 100_000):
    """賭け金を選ぶ共通UI。現在資産・ルームの上限を超えないようにする。"""
    room = get_current_room()
    max_bet = min(room["max_bet"], st.session_state.money)
    if max_bet <= 0:
        st.warning("賭け金がありません。")
        return 0

    step = 10_000 if max_bet >= 10_000 else 1_000
    default = min(50_000, max_bet)

    bet = st.slider(
        "賭け金を選択",
        min_value=step,
        max_value=int(max_bet),
        value=int(default),
        step=step,
        key=f"bet_{key}",
    )
    return bet


# ---------------------------------------------------------------------------
# 🎰 スロット
# ---------------------------------------------------------------------------
SLOT_SYMBOLS = ["🍒", "🍋", "🔔", "⭐", "💎", "7️⃣"]
SLOT_WEIGHTS = [30, 25, 20, 14, 8, 3]  # 出現しやすさ(7は激レア)


def render_slot():
    st.markdown("### 🎰 AIスロット")
    st.caption("3つの絵柄を揃えよう。777は大当たり、💎は高配当！")

    bet = _bet_input("slot")
    if st.button("🎰 スピン！", key="spin_btn", disabled=(bet <= 0)):
        result = [random.choices(SLOT_SYMBOLS, weights=SLOT_WEIGHTS, k=1)[0] for _ in range(3)]

        cols = st.columns(3)
        for c, sym in zip(cols, result):
            c.markdown(f'<div class="slot-symbol">{sym}</div>', unsafe_allow_html=True)

        if result[0] == result[1] == result[2] == "7️⃣":
            multiplier, detail = 50, "777 大当たり！"
        elif result[0] == result[1] == result[2] == "💎":
            multiplier, detail = 20, "💎💎💎 高配当！"
        elif result[0] == result[1] == result[2]:
            multiplier, detail = 8, f"{result[0]}揃い！"
        elif len(set(result)) == 2:
            multiplier, detail = 1.2, "2つ揃い(小当たり)"
        else:
            multiplier, detail = 0, "ハズレ…"

        payout = int(bet * multiplier)
        net = apply_result("スロット", bet, payout, detail)

        if net > 0:
            st.success(f"{detail} +{net:,}円 獲得！")
        elif net == 0:
            st.info("収支トントン")
        else:
            st.error(f"{detail} {net:,}円")


# ---------------------------------------------------------------------------
# 🎡 ルーレット
# ---------------------------------------------------------------------------
RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}


def render_roulette():
    st.markdown("### 🎡 ルーレット")
    st.caption("赤・黒(2倍)、または数字ピンポイント(35倍)に賭けよう。")

    bet_type = st.radio("賭け方", ["赤 / 黒", "数字(1点賭け)"], key="roulette_type", horizontal=True)

    if bet_type == "赤 / 黒":
        choice = st.radio("色を選択", ["赤", "黒"], key="roulette_color", horizontal=True)
    else:
        choice = st.number_input("数字を選択 (0〜36)", min_value=0, max_value=36, value=7, key="roulette_num")

    bet = _bet_input("roulette")

    if st.button("🎡 ルーレットを回す", key="roulette_btn", disabled=(bet <= 0)):
        result_num = random.randint(0, 36)
        if result_num == 0:
            result_color = "緑"
        elif result_num in RED_NUMBERS:
            result_color = "赤"
        else:
            result_color = "黒"

        st.markdown(f"#### 結果: **{result_num} ({result_color})**")

        if bet_type == "赤 / 黒":
            win = choice == result_color
            payout = bet * 2 if win else 0
            detail = f"{choice}に賭け → {result_color}"
        else:
            win = int(choice) == result_num
            payout = bet * 35 if win else 0
            detail = f"{choice}に賭け → {result_num}"

        net = apply_result("ルーレット", bet, payout, detail)
        if net > 0:
            st.success(f"当たり！ +{net:,}円")
        else:
            st.error(f"ハズレ… {net:,}円")


# ---------------------------------------------------------------------------
# 🎲 サイコロ対決
# ---------------------------------------------------------------------------
def render_dice():
    st.markdown("### 🎲 サイコロ対決 vs AI")
    st.caption("サイコロ2個の合計で勝負。あなたの合計がAIより大きければ勝ち！")

    bet = _bet_input("dice")
    if st.button("🎲 勝負する！", key="dice_btn", disabled=(bet <= 0)):
        player_roll = [random.randint(1, 6), random.randint(1, 6)]
        ai_roll = [random.randint(1, 6), random.randint(1, 6)]
        player_total, ai_total = sum(player_roll), sum(ai_roll)

        c1, c2 = st.columns(2)
        c1.markdown(f"**あなた** 🎲{player_roll[0]} 🎲{player_roll[1]} = {player_total}")
        c2.markdown(f"**AI** 🎲{ai_roll[0]} 🎲{ai_roll[1]} = {ai_total}")

        if player_total > ai_total:
            payout, detail = bet * 2, f"あなたの勝ち ({player_total} vs {ai_total})"
        elif player_total == ai_total:
            payout, detail = bet, f"引き分け ({player_total} vs {ai_total})"
        else:
            payout, detail = 0, f"AIの勝ち ({player_total} vs {ai_total})"

        net = apply_result("サイコロ", bet, payout, detail)
        if net > 0:
            st.success(f"{detail} → +{net:,}円")
        elif net == 0:
            st.info(f"{detail} → 掛け金は戻ってきました")
        else:
            st.error(f"{detail} → {net:,}円")


# ---------------------------------------------------------------------------
# 🃏 ブラックジャック(簡易版)
# ---------------------------------------------------------------------------
def _draw_card():
    return random.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11])  # 11=A


def _hand_value(hand):
    total = sum(hand)
    aces = hand.count(11)
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


def render_blackjack():
    st.markdown("### 🃏 ブラックジャック")
    st.caption("21に近づけよう。あなたのターン → HIT(引く) / STAND(勝負)")

    if "bj_state" not in st.session_state:
        st.session_state.bj_state = None  # None=未開始 / dict=進行中

    if st.session_state.bj_state is None:
        bet = _bet_input("bj")
        if st.button("🃏 カードを配る", key="bj_start", disabled=(bet <= 0)):
            player = [_draw_card(), _draw_card()]
            dealer = [_draw_card(), _draw_card()]
            st.session_state.bj_state = {"player": player, "dealer": dealer, "bet": bet, "done": False}
            st.rerun()
        return

    bj = st.session_state.bj_state
    player, dealer = bj["player"], bj["dealer"]

    c1, c2 = st.columns(2)
    c1.markdown(f"**あなたの手札**: {player} → 合計 {_hand_value(player)}")
    if bj["done"]:
        c2.markdown(f"**ディーラーの手札**: {dealer} → 合計 {_hand_value(dealer)}")
    else:
        c2.markdown(f"**ディーラーの手札**: [{dealer[0]}, ?]")

    if not bj["done"]:
        player_total = _hand_value(player)
        if player_total >= 21:
            bj["done"] = True
            st.rerun()

        col_hit, col_stand = st.columns(2)
        if col_hit.button("➕ HIT", key="bj_hit"):
            player.append(_draw_card())
            st.rerun()
        if col_stand.button("✋ STAND", key="bj_stand"):
            bj["done"] = True
            st.rerun()
        return

    # 勝敗判定
    player_total = _hand_value(player)
    dealer_total = _hand_value(dealer)
    while dealer_total < 17:
        dealer.append(_draw_card())
        dealer_total = _hand_value(dealer)

    bet = bj["bet"]
    if player_total > 21:
        payout, detail = 0, "バースト負け"
    elif dealer_total > 21:
        payout, detail = bet * 2, "ディーラーバースト！勝ち"
    elif player_total > dealer_total:
        payout, detail = bet * 2, f"勝ち ({player_total} vs {dealer_total})"
    elif player_total == dealer_total:
        payout, detail = bet, f"プッシュ ({player_total} vs {dealer_total})"
    else:
        payout, detail = 0, f"負け ({player_total} vs {dealer_total})"

    net = apply_result("ブラックジャック", bet, payout, detail)
    if net > 0:
        st.success(f"{detail} → +{net:,}円")
    elif net == 0:
        st.info(f"{detail} → 収支なし")
    else:
        st.error(f"{detail} → {net:,}円")

    if st.button("🔄 もう一度", key="bj_reset"):
        st.session_state.bj_state = None
        st.rerun()


# ---------------------------------------------------------------------------
# 🎁 宝箱ガチャ
# ---------------------------------------------------------------------------
GACHA_TABLE = [
    ("N", 0.55, 0.5, "⬜"),
    ("R", 0.28, 1.5, "🟦"),
    ("SR", 0.12, 5, "🟪"),
    ("SSR", 0.045, 20, "🟨"),
    ("UR", 0.005, 100, "🌈"),
]
GACHA_COST = 50_000


def render_gacha():
    st.markdown("### 🎁 宝箱ガチャ")
    st.caption(f"1回 {GACHA_COST:,}円。レア度が高いほど高配当！(UR確率0.5%)")

    room = get_current_room()
    max_pulls = max(1, min(10, st.session_state.money // GACHA_COST, room["max_bet"] // GACHA_COST))
    pulls = st.slider("何回引く？", min_value=1, max_value=int(max(1, max_pulls)), value=1, key="gacha_pulls")

    if st.button("🎁 宝箱を開ける", key="gacha_btn", disabled=(st.session_state.money < GACHA_COST)):
        total_bet = GACHA_COST * pulls
        total_payout = 0
        results = []
        for _ in range(pulls):
            rarity, prob, mult, icon = random.choices(
                GACHA_TABLE, weights=[p for _, p, _, _ in GACHA_TABLE], k=1
            )[0]
            payout = int(GACHA_COST * mult)
            total_payout += payout
            results.append(f"{icon} {rarity}(x{mult})")

        st.write(" ".join(results))
        net = apply_result("ガチャ", total_bet, total_payout, f"{pulls}連: " + ", ".join(results))
        if net > 0:
            st.success(f"+{net:,}円 獲得！")
        else:
            st.error(f"{net:,}円")

"""
Gemini API を利用した2つのAI機能。

1. analyze_player()  : プレイ履歴からギャンブル傾向をAIが分析コメント
2. generate_event()  : ランダムイベントのシナリオ文をAIが生成
   (実際の資産増減の「金額計算」はPython側の乱数で行い、AIには
    文章生成だけを任せる。これによりAPI応答が不安定でも
    ゲームバランスが崩れない設計にしている)

secrets.toml に以下を設定しておく想定:

    GEMINI_API_KEY = "your-api-key"
    # GEMINI_MODEL = "gemini-2.5-flash"  # 省略可
"""

import json
import random

import streamlit as st

try:
    import google.generativeai as genai

    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


DEFAULT_MODEL = "gemini-flash-latest"  # 万一自動検出に失敗した時の最終フォールバック

# 優先して使いたいモデルのキーワード(上にあるものほど優先)。
# 「flash」系は高速・低コストでゲームのAI演出用途に向いている。
PREFERRED_MODEL_KEYWORDS = [
    "gemini-flash-latest",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "flash-latest",
    "flash",
    "gemini-pro-latest",
    "pro",
]

# 除外したいモデル名の一部(埋め込み専用・画像専用・TTS等はチャットに使えない)
EXCLUDE_KEYWORDS = ["embedding", "vision", "tts", "image", "aqa"]


def _discover_available_model(api_key: str):
    """
    APIキーで実際に使えるモデル一覧を取得し、テキスト生成(generateContent)に
    対応しているモデルの中から一番良さそうなものを選んで返す。
    見つからない場合は None を返す。
    """
    try:
        genai.configure(api_key=api_key)
        models = list(genai.list_models())
    except Exception:
        return None

    candidates = []
    for m in models:
        methods = getattr(m, "supported_generation_methods", []) or []
        if "generateContent" not in methods:
            continue
        name = m.name.replace("models/", "")
        if any(bad in name for bad in EXCLUDE_KEYWORDS):
            continue
        candidates.append(name)

    if not candidates:
        return None

    # 優先キーワードに一致するものを順番に探す
    for keyword in PREFERRED_MODEL_KEYWORDS:
        for name in candidates:
            if keyword in name:
                return name

    # どれにも一致しなければ、とりあえず最初に見つかったものを使う
    return candidates[0]


def _get_working_model_name(api_key: str) -> str:
    """
    このセッション内で「実際に動作確認が取れたモデル名」をキャッシュして再利用する。
    未取得の場合はAPIに問い合わせて自動検出する。
    """
    # 手動でモデル名を固定したい場合は secrets.toml の GEMINI_MODEL が最優先
    manual = st.secrets.get("GEMINI_MODEL", None)
    if manual:
        return manual

    cached = st.session_state.get("_working_gemini_model")
    if cached:
        return cached

    discovered = _discover_available_model(api_key) or DEFAULT_MODEL
    st.session_state["_working_gemini_model"] = discovered
    return discovered


def _invalidate_model_cache():
    """モデルが404等で使えなかった場合、キャッシュを破棄して次回再検出させる。"""
    st.session_state.pop("_working_gemini_model", None)


def _generate_with_auto_model(prompt: str, retries: int = 2) -> str:
    """
    Geminiにプロンプトを送り、応答テキストを返す。
    モデルが利用不可(404等)の場合は自動的に別のモデルを再検出して再試行する。
    最終的に失敗したら例外を投げる(呼び出し側でフォールバック処理する想定)。
    """
    api_key = st.secrets.get("GEMINI_API_KEY", None)
    if not api_key or not GENAI_AVAILABLE:
        raise RuntimeError("Gemini APIキーが設定されていません。")

    genai.configure(api_key=api_key)

    last_error = None
    for attempt in range(retries + 1):
        model_name = _get_working_model_name(api_key)
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            text = (response.text or "").strip()
            if text:
                return text
            last_error = RuntimeError("空の応答が返されました。")
        except Exception as e:  # noqa: BLE001
            last_error = e
            error_text = str(e)
            # 404(モデルが存在しない/廃止)や 429(未対応モデル)等は
            # キャッシュを破棄して次のループで別モデルを再検出する
            if "404" in error_text or "not found" in error_text.lower():
                _invalidate_model_cache()
                continue
            # それ以外のエラー(ネットワーク等)は同じモデルで1回だけ再試行
            continue

    raise last_error if last_error else RuntimeError("Gemini API呼び出しに失敗しました。")


# ---------------------------------------------------------------------------
# ① AIギャンブル分析
# ---------------------------------------------------------------------------
def analyze_player(stats: dict, log: list, bankrupt: bool = False) -> str:
    """プレイ履歴を要約してGeminiに送り、傾向分析コメントを取得する。"""

    recent = log[-10:] if log else []
    recent_summary = "\n".join(
        f"- {g['day']}回目: {g['game']} 賭け金{g['bet']:,}円 → 損益{g['net']:+,}円"
        for g in recent
    )

    prompt = f"""
あなたはカジノに常駐するAIアナリストです。以下のプレイヤーのギャンブルデータを見て、
プレイヤーの「賭け方の傾向」「リスクの取り方」「改善点」を、カジノディーラー風の
少し挑発的だが的確な口調で3〜5文の日本語コメントとして返してください。
数値の再掲は最小限にし、傾向の指摘を中心にしてください。

【統計データ】
総プレイ回数: {stats['total_plays']}
勝率: {stats['win_rate']:.1f}%
平均賭け金: {stats['avg_bet']:.0f}円
最大利益: {stats['max_profit']:+,}円
最大損失: {stats['max_loss']:+,}円
現在資産: {st.session_state.money:,}円
破産状態: {"はい" if bankrupt else "いいえ"}

【直近のプレイ履歴】
{recent_summary if recent_summary else "(まだプレイ履歴がありません)"}

出力はコメント本文のみ。前置きや「はい、分析します」等は不要です。
"""

    if not GENAI_AVAILABLE or not st.secrets.get("GEMINI_API_KEY", None):
        return _fallback_analysis(stats, bankrupt)

    try:
        return _generate_with_auto_model(prompt)
    except Exception as e:  # noqa: BLE001
        return _fallback_analysis(stats, bankrupt) + f"\n\n(AI接続エラー: {e})"


def _fallback_analysis(stats: dict, bankrupt: bool) -> str:
    """API未設定・エラー時に表示する簡易分析(ルールベース)。"""
    if stats["total_plays"] == 0:
        return "まだデータがありません。まずは何か賭けてみましょう。"

    if bankrupt:
        return (
            "資産をすべて失いましたね。取り戻そうとして賭け金を上げていく"
            "典型的な『取り返しパターン』が見られます。次はベット額を"
            "資産の一定割合に固定するルールを決めてから挑みましょう。"
        )

    if stats["win_rate"] >= 55:
        return "勝率は悪くありません。ただし勝率だけでなく、1回あたりの損益の大きさにも注目しましょう。"
    if stats["max_loss"] < -stats["avg_bet"] * 3:
        return "大きな一撃を狙う場面が目立ちます。連敗時にベットを上げていないか振り返ってみましょう。"
    return "堅実な賭け方が続いています。このペースを維持できるかが今後の分かれ目です。"


# ---------------------------------------------------------------------------
# ② AIイベント生成
# ---------------------------------------------------------------------------
FALLBACK_EVENTS = [
    {
        "title": "怪しい投資話",
        "description": "カジノのバーで出会った男から「必ず儲かる仮想通貨がある」と持ちかけられた。",
        "option_a": "話に乗ってみる",
        "option_b": "丁寧に断る",
    },
    {
        "title": "VIPからの誘い",
        "description": "常連の富豪から、非公開の高額テーブルに招待された。",
        "option_a": "招待を受ける",
        "option_b": "今日は遠慮する",
    },
    {
        "title": "ディーラーの噂話",
        "description": "『今日のルーレットは大きく荒れる』という噂を耳にした。",
        "option_a": "噂を信じて大勝負に出る",
        "option_b": "いつも通り慎重にいく",
    },
]


def generate_event() -> dict:
    """ランダムイベントのシナリオ(タイトル・説明・選択肢2つ)をAIで生成する。"""
    if not GENAI_AVAILABLE or not st.secrets.get("GEMINI_API_KEY", None):
        return random.choice(FALLBACK_EVENTS)

    prompt = """
あなたはギャンブルシミュレーションゲームのシナリオライターです。
プレイヤーに提示するランダムイベントを1つ、日本語で創作してください。
内容は「怪しい儲け話」「カジノ内でのちょっとした出来事」「掘り出し物のチャンス」
などギャンブラーの日常に起こりそうな、軽いトーンの出来事にしてください。

出力は必ず以下のJSON形式のみで、他の文章は一切含めないでください。

{
  "title": "10文字程度の短いタイトル",
  "description": "状況説明。40〜80文字程度。",
  "option_a": "選択肢A(リスクを取る系の行動)。10文字程度",
  "option_b": "選択肢B(安全策を取る系の行動)。10文字程度"
}
"""

    try:
        text = _generate_with_auto_model(prompt)
        text = text.replace("```json", "").replace("```", "").strip()
        data = json.loads(text)
        assert all(k in data for k in ("title", "description", "option_a", "option_b"))
        return data
    except Exception:  # noqa: BLE001
        return random.choice(FALLBACK_EVENTS)


def resolve_event_choice(choice: str) -> int:
    """
    選択(A=リスク重視 / B=安全策)に応じて、乱数で資産の増減額を決定する。
    金額計算はAIに任せず、ここでゲームバランスを管理する。
    """
    money = st.session_state.money
    stake = max(10_000, int(money * 0.1))  # 資産の10%を基準にする

    if choice == "A":
        # リスクを取る: 大きく減る可能性もあるが、大きく増える可能性もある
        outcome = random.choices(
            population=["big_loss", "loss", "big_win"],
            weights=[35, 30, 35],
            k=1,
        )[0]
        if outcome == "big_loss":
            return -int(stake * random.uniform(0.8, 1.5))
        elif outcome == "loss":
            return -int(stake * random.uniform(0.2, 0.6))
        else:
            return int(stake * random.uniform(1.0, 3.0))
    else:
        # 安全策: 増減の幅は小さい
        outcome = random.choices(
            population=["small_loss", "flat", "small_win"],
            weights=[25, 30, 45],
            k=1,
        )[0]
        if outcome == "small_loss":
            return -int(stake * random.uniform(0.05, 0.2))
        elif outcome == "flat":
            return 0
        else:
            return int(stake * random.uniform(0.1, 0.4))

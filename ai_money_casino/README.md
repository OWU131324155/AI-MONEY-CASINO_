# 🎰 AI MONEY CASINO

100万円から始める人生ギャンブルシミュレーター。Streamlit + Gemini API で作るミニゲーム集アプリ。

## ファイル構成

```
ai_money_casino/
├── app.py                     # メインアプリ(ページ制御・全体レイアウト)
├── requirements.txt
├── .streamlit/
│   └── secrets.toml.example   # APIキー設定のテンプレート
└── modules/
    ├── state.py                # 資産・履歴などセッション状態の管理
    ├── style.py                 # カジノ風CSS
    ├── games.py                  # 各ミニゲームのロジック&UI
    ├── ai_features.py             # Gemini APIによるAI分析・イベント生成
    └── charts.py                   # グラフ・表による可視化
```

## セットアップ

```bash
pip install -r requirements.txt
```

`.streamlit/secrets.toml` を作成し、Gemini APIキーを設定してください
(`.streamlit/secrets.toml.example` をコピーして書き換えてもOKです)。

```toml
GEMINI_API_KEY = "your-api-key-here"
```

※ APIキーが無い/接続に失敗した場合でも、AI機能はルールベースの
　フォールバック応答に自動で切り替わるため、アプリ自体は問題なく動作します。

## 実行

```bash
streamlit run app.py
```

## 実装済み機能

- 💰 資産管理(開始資金100万円、増減の常時表示)
- 🎮 ミニゲーム5種: スロット / ルーレット / サイコロ対決 / ブラックジャック / 宝箱ガチャ
- 🏛️ 資産額に応じたルーム解放(初心者→VIP→高額ギャンブル)
- 🤖 AIギャンブル分析(Gemini APIでプレイ傾向をコメント)
- 🎁 AIランダムイベント(Gemini APIでシナリオ生成、結果はゲーム側の乱数で計算)
- 📊 データ可視化: 資産推移グラフ、ゲーム別収支、勝率・最大利益・最大損失などの統計、プレイ履歴表
- 💥 破産時のAI最終分析画面
- 🎨 黒×金×ネオンのカジノ風UI(カード型レイアウト、大型資産表示)

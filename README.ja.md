# operantkit

:gb: [English README](README.md)

`operantkit` は、[OperantKit](https://github.com/OperantKit) の中核ライブラリと `operant` コマンドをまとめて入れるパッケージです。このリポジトリ (operantkit-py) には、古典実験を仮想被験体で再現する例も入っています。パッケージ自身のコードはありません。個々のパッケージを使う前に、よく知られた結果で OperantKit が何をするかを見たいときは、ここから始めてください。

- **古典的な結果を最初から最後まで再現します。** FI スキャロップ、DRL 下の反応、並立 VI VI のマッチングを、スケジュールの式からイベントログと図まで通しで走らせます。
- **すべて公開のパイプラインです。** 例ごとに固有なのは仮想被験体だけです。
- **再現できます。** セッション時間は模擬時計で進み、乱数はすべて seed で固定されるので、何度実行しても同じログが書かれます。

## インストール


Python 3.11 以上が必要です。OperantKit の各パッケージはまだ PyPI に登録されていないので、名前で `operantkit` を入れても、この repo だけを GitHub から入れても、依存が見つからずに失敗します。メタパッケージを、それが依存するライブラリと一緒に GitHub から入れます。必要な外部ライブラリ 3 つ (NumPy・SciPy・Matplotlib) は PyPI から入ります:

```bash
# PyPI に公開されるまでは、OperantKit の依存と一緒に GitHub から入れる。
pip install git+https://github.com/OperantKit/contingency-dsl-py \
            git+https://github.com/OperantKit/contingency-py \
            git+https://github.com/OperantKit/experiment-core \
            git+https://github.com/OperantKit/session-recorder \
            git+https://github.com/OperantKit/session-runner \
            git+https://github.com/OperantKit/session-analyzer \
            git+https://github.com/OperantKit/experiment-io \
            git+https://github.com/OperantKit/operantkit-cli \
            git+https://github.com/OperantKit/operantkit-py
```

これはメタパッケージが依存する組に、メタパッケージ自身を足したものです。依存は pip が解決するので、`pip check` は何も報告しません。シリアルポートの機器を使う場合は `pip install pyserial` も入れます。

## 例

このリポジトリを clone し、Herrnstein (1961) の並立 VI VI の条件を再現します:

```bash
git clone https://github.com/OperantKit/operantkit-py
cd operantkit-py
python examples/concurrent_vi_matching/run.py
```

変動時隔 (VI) スケジュールの組 4 つを、それぞれ 1.5 秒の切り替え遅延付きで (例: `Conc(VI 135-s, VI 270-s, COD=1.5-s)`)、強化の多いキーへ反応を移していく仮想被験体に対して走らせます。条件ごとに OKL (OperantKit Log) 形式のイベントログを 1 つと、`concurrent_vi_matching.png` (強化の相対頻度に対する反応の相対頻度と対角線の図) を書き出し、条件ごとの件数と一般化マッチング法則の当てはめを表示します。出力の末尾:

```
  "sensitivity": 0.941,
  "bias": -0.09,
  "r_squared": 0.953,
  "max_deviation": 0.057
}
```

実行には約 20 秒かかりました。被験体はこの例のために書いたモデルなので、この当てはめが示すのは、スケジュール・切り替え遅延・ログ・分析が一緒に正しく動くことであって、動物についての証拠ではありません。

## 例の一覧

| 例 | 実験 | スケジュール |
|---|---|---|
| [fi_scallop](examples/fi_scallop/README.md) | 固定時隔スキャロップ: 強化子の後に休止し、その後反応が加速する (Ferster & Skinner, 1957) | `FI 60-s` |
| [concurrent_vi_matching](examples/concurrent_vi_matching/README.md) | 反応の相対頻度が強化の相対頻度に従う (Herrnstein, 1961) | `Conc(VI 180-s, VI 180-s, COD=1.5-s)` ほか 3 組 |
| [drl_irt](examples/drl_irt/README.md) | 低反応率分化強化: 反応間時間が伸び、反応率が下がる (Ferster & Skinner, 1957) | `DRL 10-s` |
| [paper_procedure](examples/paper_procedure/README.md) | 公刊論文の手続きを DOI から走らせ、論文の質的なパターンと照合する | 論文の方法セクションから抽出 |

各例は、ログと図を自分の `run.py` の隣に書き出します。詳しくは [examples/README.md](examples/README.md) を参照してください。`tests/test_examples.py` はすべての例を実行してパターンを確かめ、`tests/laws/` は模擬した FI・並立 VI VI・比率と時隔の比較・罰つき VI・自由オペラント回避の反応を、原論文が報告した値と比べます (出典は各テストファイルにあります)。罰と回避の法則は contingency-py の Gymnasium 環境で Q 学習のエージェントを走らせ、回避の法則 (反応-shock 間隔が長いほど反応率が下がる) は期待どおりの不合格 (xfail) として記録しています。どの被験体がどの法則に従う見込みかの表 (文献の模型 2 つ — 選択としての再燃 (Resurgence as Choice) と Killeen の MPR — を公表されたパラメータで含む) は、生成物の [docs/ja/law-suite.md](docs/ja/law-suite.md) にあります。

## 法則スイート

`tests/laws/` の試験は、解析の選択肢 (何セッションを合算するか、どう当てはめるか、どの seed を使うか) をそれぞれ 1 つの値に固定しています。判定がその値に依るかを見るために、選択肢ごとに置いた複数の値のすべての組み合わせで同じ判定を繰り返します。この組み合わせの格子は、Steegen et al. (2016) の多元宇宙分析 (multiverse analysis) にならった物です。測る物が変わる選択肢は格子に入れません (Del Giudice & Gangestad, 2021)。選択肢と、動かさない物は `tests/laws/multiverse_<law>.py` に書いてあります。

- **判定:** 1 つの点で、真の被験体がすべて検査に通り、対照がどれも通らないこと。検査は、その検査を変えうる選択肢の組み合わせごとに 1 回だけ数えるので、同じ法則でも検査によって点の数が違います。
- **裏返った:** 真の被験体が落ちたか、対照が通った点です。*計算不能* は、測度に値が無かった点 (たとえば 0 の対数) です。
- **固定した物:** 合否の閾値 (公表された値にこのスイートが足した余白を含む)、スケジュール (変動比率の値の列の seed `fh_seed` を除く)、被験体のパラメータはどの点でも同じで、この結果から選び直しません。
- **割合の読み方:** すべての点で保たれた法則も、この格子の中で保たれただけで、あらゆる解析で保たれるとは言えません。格子の値の一部は文献の値ではありません。データの量 (`sessions`・`reinforcers`) は、学習する被験体が経験する量も変えるので、これが判定を動かす法則では値どうしが同等ではなく、その割合は探索的な物です。

次のコマンドは、すべての格子を走らせ、下の表を両方の README に書き込みます (`test` の追加依存が必要です)。実行は seed で固定してあるので、パッケージの版が同じなら再実行しても同じ表になります。実行の記録は指定したディレクトリに残り、もう一度起動すると続きから始まります:

```bash
python tests/laws/multiverse_table.py --runs /tmp/law-grid
```

<!-- law-grid:begin (written by tests/laws/multiverse_table.py) -->

**判定が保たれた点。**

| 法則 | 検査 | 点 | 保たれた | 裏返った | 計算不能 | 裏返した被験体 |
|---|---|---|---|---|---|---|
| FI スキャロップ | 判定する検査すべて | 108 | 108/108 (100%) | 0 | 0 | — |
| FI スキャロップ | F1 | 36 | 36/36 (100%) | 0 | 0 | — |
| FI スキャロップ | F2 | 6 | 6/6 (100%) | 0 | 0 | — |
| FI スキャロップ | F2aux | 6 | 6/6 (100%) | 0 | 0 | — |
| FI スキャロップ | F3 | 36 | 36/36 (100%) | 0 | 0 | — |
| FI スキャロップ | F4 | 6 | 6/6 (100%) | 0 | 0 | — |
| VR とヨークした VI | 判定する検査すべて | 81 | 29/81 (35%) | 52 | 0 | — |
| VR とヨークした VI | V1 | 81 | 29/81 (35%) | 52 | 0 | `IrtCopyistSubject` 7, `MprSubject` 48 |
| 一般化マッチング | 判定する検査すべて | 108 | 104/108 (96%) | 4 | 0 | — |
| 一般化マッチング | M1 | 108 | 104/108 (96%) | 4 | 0 | `MatchingSubject` 4 |
| 一般化マッチング | M2 | 54 | 54/54 (100%) | 0 | 0 | — |
| 罰と回避 | 判定する検査すべて | 9 | 9/9 (100%) | 0 | 0 | — |
| 罰と回避 | P1 | 9 | 9/9 (100%) | 0 | 0 | — |

**裏返った点。**

- FI スキャロップ: この格子 (`min_responses`, `grid`, `averaging`, `first_interval`, `seeds`) の 108 点では 0 件。
- 罰と回避: この格子 (`eval_seed_offset`, `seeds`) の 9 点では 0 件。

<details><summary>裏返った点。裏返した被験体ごとに 1 行 (59 行)</summary>

| 法則 | 検査 | 選択肢 | 被験体 | 値 |
|---|---|---|---|---|
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 0-9 | `IrtCopyistSubject` | 1.463 [1.134, 1.829] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.483 [1.440, 1.515] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 0-9 | `IrtCopyistSubject` | 1.354 [1.150, 2.115] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.480 [1.378, 1.549] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.458 [1.418, 1.494] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.494 [1.430, 1.559] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `IrtCopyistSubject` | 1.405 [1.189, 1.903] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.457 [1.359, 1.529] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.439 [1.395, 1.472] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 42, `seeds` 0-9 | `IrtCopyistSubject` | 1.381 [1.095, 2.093] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.490 [1.409, 1.562] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 0-9 | `IrtCopyistSubject` | 1.428 [1.172, 2.226] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 0-9 | `MprSubject` | 1.482 [1.423, 1.596] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.499 [1.431, 1.551] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.470 [1.386, 1.543] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.455 [1.396, 1.565] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.465 [1.408, 1.517] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.444 [1.361, 1.524] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 42, `seeds` 0-9 | `IrtCopyistSubject` | 1.426 [1.186, 1.707] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 42, `seeds` 10-19 | `MprSubject` | 1.496 [1.429, 1.585] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 0-9 | `MprSubject` | 1.482 [1.449, 1.553] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.477 [1.409, 1.568] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.484 [1.449, 1.578] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.455 [1.424, 1.529] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `IrtCopyistSubject` | 1.497 [1.239, 2.006] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.458 [1.390, 1.543] |
| VR とヨークした VI | V1 | `reinforcers` 60, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.465 [1.430, 1.554] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.487 [1.451, 1.530] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.499 [1.428, 1.541] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.466 [1.452, 1.535] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.498 [1.448, 1.574] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.479 [1.406, 1.531] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.457 [1.430, 1.505] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.499 [1.431, 1.527] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.493 [1.435, 1.574] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.489 [1.407, 1.564] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.487 [1.429, 1.520] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.484 [1.417, 1.546] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 0-9 | `MprSubject` | 1.496 [1.455, 1.537] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.491 [1.432, 1.538] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.484 [1.437, 1.518] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.478 [1.418, 1.528] |
| VR とヨークした VI | V1 | `reinforcers` 90, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.494 [1.450, 1.530] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 42, `seeds` 20-29 | `MprSubject` | 1.498 [1.473, 1.519] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 43, `seeds` 20-29 | `MprSubject` | 1.485 [1.463, 1.506] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.493 [1.422, 1.545] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 100, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.472 [1.451, 1.494] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.496 [1.398, 1.575] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.487 [1.460, 1.528] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 200, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.498 [1.424, 1.555] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 42, `seeds` 10-19 | `MprSubject` | 1.496 [1.452, 1.553] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 43, `seeds` 10-19 | `MprSubject` | 1.486 [1.440, 1.544] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 0-9 | `MprSubject` | 1.488 [1.451, 1.518] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 10-19 | `MprSubject` | 1.476 [1.432, 1.527] |
| VR とヨークした VI | V1 | `reinforcers` 120, `yoked_seed_offset` 300, `fh_seed` 44, `seeds` 20-29 | `MprSubject` | 1.492 [1.447, 1.531] |
| 一般化マッチング | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` least squares, `seeds` 10-19 | `MatchingSubject` | 0.889 [0.829, 1.013] |
| 一般化マッチング | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` least squares, `seeds` 20-29 | `MatchingSubject` | 0.925 [0.813, 0.972] |
| 一般化マッチング | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 10-19 | `MatchingSubject` | 0.888 [0.829, 1.012] |
| 一般化マッチング | M1 | `pooled` 3, `sessions` 10, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 20-29 | `MatchingSubject` | 0.925 [0.819, 0.973] |

</details>

**結論を動かす選択肢。** 選択肢を各値に固定したときに、判定が保たれた点の数 (太字は法則の試験が使う値)。その選択肢だけが違う 2 つの点で判定が違えば、判定を動かす選択肢とする。

| 法則 | 選択肢 | 値ごとの保たれた点 | 判定を動かす |
|---|---|---|---|
| FI スキャロップ | `min_responses` | 4: 36/36; **8**: 36/36; 12: 36/36 | いいえ |
| FI スキャロップ | `grid` | 100: 36/36; **200**: 36/36; 400: 36/36 | いいえ |
| FI スキャロップ | `averaging` | **median**: 54/54; mean: 54/54 | いいえ |
| FI スキャロップ | `first_interval` | **kept**: 54/54; dropped: 54/54 | いいえ |
| FI スキャロップ | `seeds` | **0-9**: 36/36; 10-19: 36/36; 20-29: 36/36 | いいえ |
| VR とヨークした VI | `reinforcers` | 60: 3/27; **90**: 11/27; 120: 15/27 | はい |
| VR とヨークした VI | `yoked_seed_offset` | **100**: 9/27; 200: 11/27; 300: 9/27 | はい |
| VR とヨークした VI | `fh_seed` | **42**: 18/27; 43: 10/27; 44: 1/27 | はい |
| VR とヨークした VI | `seeds` | **0-9**: 12/27; 10-19: 9/27; 20-29: 8/27 | はい |
| 一般化マッチング | `pooled` | 3: 32/36; **5**: 36/36; 7: 36/36 | はい |
| 一般化マッチング | `sessions` | **10**: 32/36; 20: 36/36; 30: 36/36 | はい |
| 一般化マッチング | `combining` | **ratio of sums**: 50/54; mean of sessions: 54/54 | はい |
| 一般化マッチング | `fit` | **least squares**: 52/54; Theil-Sen: 52/54 | いいえ |
| 一般化マッチング | `seeds` | **0-9**: 36/36; 10-19: 34/36; 20-29: 34/36 | はい |
| 罰と回避 | `eval_seed_offset` | **1000**: 3/3; 2000: 3/3; 3000: 3/3 | いいえ |
| 罰と回避 | `seeds` | **0-9**: 3/3; 10-19: 3/3; 20-29: 3/3 | いいえ |

**記録だけで判定しない検査。** 法則の試験が想定内の失敗 (strict xfail) とした検査と、V2 (`IrtCopyistSubject` は通る見込み、`MprSubject` は落ちる見込みで、対照の `VirtualSubject` も通る)。`q` は Q 学習のエージェント。

| 法則 | 検査 | 被験体 | 点 | 通った | 落ちた | 計算不能 |
|---|---|---|---|---|---|---|
| FI スキャロップ | F1 | `MprSubject` | 36 | 0 | 36 | 0 |
| FI スキャロップ | F2 | `MprSubject` | 6 | 0 | 6 | 0 |
| FI スキャロップ | F2aux | `MprSubject` | 6 | 0 | 6 | 0 |
| FI スキャロップ | F3 | `MprSubject` | 36 | 0 | 36 | 0 |
| FI スキャロップ | F4 | `MprSubject` | 6 | 0 | 6 | 0 |
| VR とヨークした VI | V2 | `IrtCopyistSubject` | 81 | 81 | 0 | 0 |
| VR とヨークした VI | V2 | `MprSubject` | 81 | 0 | 81 | 0 |
| VR とヨークした VI | V2 | `VirtualSubject` | 81 | 81 | 0 | 0 |
| VR とヨークした VI | V3 | `IrtCopyistSubject` | 18 | 0 | 18 | 0 |
| VR とヨークした VI | V3 | `MprSubject` | 18 | 0 | 18 | 0 |
| 一般化マッチング | M1 | `RaCSubject` | 108 | 4 | 104 | 0 |
| 罰と回避 | A1 | `q` | 9 | 0 | 9 | 0 |

記録だけの検査が通った点 (ほかの点では通らない):

- 一般化マッチング, M1, `RaCSubject`: `pooled` 3, `sessions` 30, `combining` ratio of sums, `fit` least squares, `seeds` 0-9
- 一般化マッチング, M1, `RaCSubject`: `pooled` 3, `sessions` 30, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 0-9
- 一般化マッチング, M1, `RaCSubject`: `pooled` 7, `sessions` 30, `combining` ratio of sums, `fit` least squares, `seeds` 0-9
- 一般化マッチング, M1, `RaCSubject`: `pooled` 7, `sessions` 30, `combining` ratio of sums, `fit` Theil-Sen, `seeds` 0-9

<!-- law-grid:end -->

## 入るもの

| パッケージ | import 名 | 役割 |
|---|---|---|
| [contingency-dsl-py](https://github.com/OperantKit/contingency-dsl-py) | `contingency_dsl` | スケジュール記述言語 contingency-dsl のパーサ |
| [contingency-py](https://github.com/OperantKit/contingency-py) | `contingency` | 強化スケジュールのエンジン |
| [experiment-core](https://github.com/OperantKit/experiment-core) | `experiment_core` | セッションの開始から終了までの管理、実験の文脈、リニューアルのデザイン |
| [session-runner](https://github.com/OperantKit/session-runner) | `session_runner` | セッションを進め、イベントを受け渡す |
| [session-recorder](https://github.com/OperantKit/session-recorder) | `session_recorder` | OKL イベントログの書き出しと読み込み |
| [session-analyzer](https://github.com/OperantKit/session-analyzer) | `session_analyzer` | 累積記録・統計・モデルの当てはめ |
| [experiment-io](https://github.com/OperantKit/experiment-io) | `experiment_io` | 機器の入出力: 仮想・シリアルポート・HIL (hardware-in-the-loop) のバックエンド |
| [operantkit-cli](https://github.com/OperantKit/operantkit-cli) | `operantkit_cli` | `operant run` コマンド |

含まれないもの: 方法セクションの道具 ([contingency-dsl2procedure](https://github.com/OperantKit/contingency-dsl2procedure)、[contingency-procedure2dsl](https://github.com/OperantKit/contingency-procedure2dsl))、アシスタントとの連携 ([operantkit-mcp](https://github.com/OperantKit/operantkit-mcp))、[schedule-writer](https://github.com/OperantKit/schedule-writer) や [session-visualizer](https://github.com/OperantKit/session-visualizer) などの作成・表示の道具。これらは別に入れてください。

## 制限

- **まだ PyPI にありません。** 公開までは、上の `--no-deps` のインストールを使ってください。
- **被験体はモデルです。** 各例の被験体は、その実験のパターンを出すように書かれています。例が示すのは、OperantKit が書いたとおりに随伴性を提示することであり、あなたの動物がどう振る舞うかの予測ではありません。

## 参考文献

Del Giudice, M., & Gangestad, S. W. (2021). A traveler's guide to the multiverse: Promises, pitfalls, and a framework for the evaluation of analytic decisions. *Advances in Methods and Practices in Psychological Science*, *4*(1). https://doi.org/10.1177/2515245920954925

Ferster, C. B., & Skinner, B. F. (1957). *Schedules of reinforcement*. Appleton-Century-Crofts. https://doi.org/10.1037/10627-000

Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*(3), 267–272. https://doi.org/10.1901/jeab.1961.4-267

Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science*, *11*(5), 702–712. https://doi.org/10.1177/1745691616658637

## ライセンス

MIT。[LICENSE](LICENSE) を参照してください。

# 法則スイートの判定は解析の選び方に依るか

:gb: [English](../en/law-grid.md)

法則の試験そのものは [法則スイート](law-suite.md) にあります。

`tests/laws/` の試験は、解析の選択肢 (何セッションを合算するか、どう当てはめるか、どの seed を使うか) をそれぞれ 1 つの値に固定しています。判定がその値に依るかを見るために、選択肢ごとに置いた複数の値のすべての組み合わせで同じ判定を繰り返します。この組み合わせの格子は、Steegen et al. (2016) の多元宇宙分析 (multiverse analysis) にならった物です。測る物が変わる選択肢は格子に入れません (Del Giudice & Gangestad, 2021)。選択肢と、動かさない物は `tests/laws/multiverse_<law>.py` に書いてあります。

- **判定:** 1 つの点で、真の被験体がすべて検査に通り、対照がどれも通らないこと。検査は、その検査を変えうる選択肢の組み合わせごとに 1 回だけ数えるので、同じ法則でも検査によって点の数が違います。
- **裏返った:** 真の被験体が落ちたか、対照が通った点です。*計算不能* は、測度に値が無かった点 (たとえば 0 の対数) です。
- **固定した物:** 合否の閾値 (公表された値にこのスイートが足した余白を含む)、スケジュール (変動比率の値の列の seed `fh_seed` を除く)、被験体のパラメータはどの点でも同じで、この結果から選び直しません。
- **割合の読み方:** すべての点で保たれた法則も、この格子の中で保たれただけで、あらゆる解析で保たれるとは言えません。格子の値の一部は文献の値ではありません。データの量 (`sessions`・`reinforcers`) は、学習する被験体が経験する量も変えるので、これが判定を動かす法則では値どうしが同等ではなく、その割合は探索的な物です。

次のコマンドは、すべての格子を走らせ、下の表をこのページと英語版に書き込みます (`test` の追加依存が必要です)。実行は seed で固定してあるので、パッケージの版が同じなら再実行しても同じ表になります。実行の記録は指定したディレクトリに残り、もう一度起動すると続きから始まります:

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

## 参考文献

Del Giudice, M., & Gangestad, S. W. (2021). A traveler's guide to the multiverse: Promises, pitfalls, and a framework for the evaluation of analytic decisions. *Advances in Methods and Practices in Psychological Science*, *4*(1). https://doi.org/10.1177/2515245920954925

Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science*, *11*(5), 702–712. https://doi.org/10.1177/1745691616658637

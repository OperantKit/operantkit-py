# operantkit-py

:gb: [English README](README.md)

**強化スケジュールの実験を、ノートパソコン 1 台で。** `pip install` 1 回で、セッションを走らせ、記録し、累積記録を描くところまでそろいます。

<table>
<tr>
<td align="center"><img src="https://raw.githubusercontent.com/OperantKit/operantkit-py/main/examples/fi_scallop/fi_scallop.png" width="430" alt="FI 60-s の累積記録。強化子の後は線が平らになり、次の強化子に向かってだんだん急になる"><br><b>FI スキャロップ</b><br>休んで、だんだん速く</td>
<td align="center"><img src="https://raw.githubusercontent.com/OperantKit/operantkit-py/main/examples/concurrent_vi_matching/concurrent_vi_matching.png" width="300" alt="並立 VI VI の散布図。横軸が強化子の割合、縦軸が反応の割合で、4 つの点が対角線の近くに並ぶ"><br><b>対応法則</b><br>強化子の割合に沿って選ぶ</td>
</tr>
</table>

<p align="center"><i>どちらも、模擬の被験体を走らせた結果です。スクリプト 1 つで手元に出ます。</i></p>

- **実験箱がなくても始められます。** 模擬の被験体がレバーを押します。
- **3 つのコマンドで図まで。** 書いた式が、数秒で累積記録になります。
- **古典の実験が入っています。** スキャロップ、対応法則、DRL。走らせて、条件を変えて、もう一度。
- **論文を DOI から走らせられます。** 公刊された手続きを取り出し、論文が報告したパターンが出るかまで判定します。
- **そのまま本番へ。** 実験箱につないでも、スケジュールの書き方は変わりません。

```bash
pip install operantkit-py
operantkit-py run --schedule "FI 60-s" --output fi60.txt --exit-reinforcers 5
operantkit-analyze plot fi60.txt -o fi60.png    # 累積記録
```

Python 3.11 以上で使えます。`"FI 60-s"` を `"VR 20"` や `"Conc(VI 30-s, VI 60-s, COD=2-s)"` に替えれば、それだけで別の実験です。

## 教科書の図を、自分で出す

```bash
git clone https://github.com/OperantKit/operantkit-py
cd operantkit-py
python examples/fi_scallop/run.py
```

| 例 | 見えるもの | スケジュール |
|---|---|---|
| [fi_scallop](examples/fi_scallop/README.ja.md) | 強化子の後に休み、だんだん速くなる (Ferster & Skinner, 1957) | `FI 60-s` |
| [concurrent_vi_matching](examples/concurrent_vi_matching/README.ja.md) | 2 つのキーへの反応が、強化子の配分に沿って分かれる (Herrnstein, 1961) | `Conc(VI 135-s, VI 270-s, COD=1.5-s)` ほか |
| [drl_irt](examples/drl_irt/README.ja.md) | 反応の間隔が空き、反応率が下がる (Ferster & Skinner, 1957) | `DRL 10-s` |

どれも短い `run.py` 1 つなので、授業の題材にも、自分のシミュレーションの出発点にもなります。乱数の種を決めてあるので、学生全員の画面に同じログが出ます。

## 論文を、DOI から走らせる

```bash
python examples/paper_procedure/run.py --doi 10.1016/j.beproc.2004.08.007
```

Higa and Simm (2004) の Method 節から取り出した `FI30s` を模擬の被験体で走らせ、累積記録を描きます。最後に、区間が進むほど反応が速くなるという報告どおりのパターンが出たかを判定します。

```text
"responses": 640,
"reinforcers": 30,
"matched": true
```

[載っている論文と判定のしかた →](examples/paper_procedure/README.ja.md)

## 中に入っているもの

1 つの工程に 1 つのパッケージ。まとめて入り、どれも単独で使えます。

| 工程 | パッケージ | import 名 |
|---|---|---|
| 式を読む | [contingency-dsl-py →](https://github.com/OperantKit/contingency-dsl-py) | `contingency_dsl` |
| 強化を判定する | [contingency-py →](https://github.com/OperantKit/contingency-py) | `contingency` |
| セッションの状態を持つ | [experiment-core →](https://github.com/OperantKit/experiment-core) | `experiment_core` |
| セッションを進める | [session-runner →](https://github.com/OperantKit/session-runner) | `session_runner` |
| 装置や模擬の被験体とやり取りする | [experiment-io →](https://github.com/OperantKit/experiment-io) | `experiment_io` |
| ログを書く・読む | [session-recorder →](https://github.com/OperantKit/session-recorder) | `session_recorder` |
| ログを描く・分析する | [session-analyzer →](https://github.com/OperantKit/session-analyzer) | `session_analyzer` |
| 全部をコマンドで行う | [operantkit-cli →](https://github.com/OperantKit/operantkit-cli) | `operantkit_cli` |

シリアルポートの機器を使うときは `'operantkit-py[hw-serial]'` を入れます。

さらに広げるなら:

- 式と Method 節を行き来する: [contingency-dsl2procedure →](https://github.com/OperantKit/contingency-dsl2procedure) と [contingency-procedure2dsl →](https://github.com/OperantKit/contingency-procedure2dsl)
- AI アシスタントから使う: [operantkit-mcp →](https://github.com/OperantKit/operantkit-mcp)
- 走っているセッションを見る: [session-visualizer →](https://github.com/OperantKit/session-visualizer)

## 結果の読み方

例の被験体は、その実験のパターンが出るように書いてあります。例から分かるのは、スケジュールが書いたとおりに働いたことです。動物がどう振る舞うかの予測にはなりません。

どの模擬の被験体がどの法則に従うかは、法則ごとに調べてあります。[法則スイート →](docs/ja/law-suite.md) [判定は解析の選び方に依るか →](docs/ja/law-grid.md) [被験体の値に依るか →](docs/ja/law-sensitivity.md)

## 落ちたとき

`operantkit-py` は詳細をファイルに残します。[読み方と報告のしかた →](https://github.com/OperantKit/operantkit-cli/blob/main/README.ja.md#落ちたとき)

## 参考文献

- Ferster, C. B., & Skinner, B. F. (1957). *Schedules of reinforcement*. Appleton-Century-Crofts. https://doi.org/10.1037/10627-000
- Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*(3), 267–272. https://doi.org/10.1901/jeab.1961.4-267
- Higa, J. J., & Simm, L. A. (2004). Interval timing in Siamese fighting fish (*Betta splendens*). *Behavioural Processes*, *67*, 501–509. https://doi.org/10.1016/j.beproc.2004.08.007

MIT ライセンスです。[LICENSE](LICENSE) を参照してください。

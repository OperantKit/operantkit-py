# 例: 古典実験

:gb: [English](README.md)

各例は、古典実験の行動パターンを仮想被験体で再現する。使うのは OperantKit の公開パイプラインだけである: contingency-dsl の文字列、それを変換した contingency-py のスケジュール、session-runner、experiment-io の `drive()`、session-analyzer で解析する OKL v1 ログ。例ごとに固有なのは被験体だけで、被験体はスケジュールが提示した強化子を受け取るだけで、スケジュールそのものについては何も知らない。

## 実行

```bash
pip install operantkit-py
python examples/<name>/run.py
```

各 `run.py` は引数なしで動き、OKL ログと図を同じフォルダに書く。セッション時間は模擬なので数秒で終わり、seed を固定すると OKL ログがバイト単位で一致する。被験体は experiment-io にある。インストール済みの experiment-io に無い場合は <https://github.com/OperantKit/experiment-io> から入れる。`tests/test_examples.py` が全部の例を走らせてパターンを検査する。

`probabilistic_reversal` だけは上と違う。手続きを書く DSL の記法が無いので、contingency-py のスケジュールを `ScheduleEnv` で、同じパッケージの Q 学習に走らせ、OKL ログの代わりに CSV を書く。試験のファイルも別にある。被験体は、パターンを再現するために書いた物ではない。

## 例の一覧

| 例 | 実験 | 一次ソース | DSL | コマンド | 図 |
|---|---|---|---|---|---|
| [fi_scallop](fi_scallop/README.ja.md) | 定間隔スキャロップ: 強化のたびに休止し、その後反応が加速する | Ferster & Skinner (1957) | `FI 60-s` | `python examples/fi_scallop/run.py` | 累積記録 |
| [concurrent_vi_matching](concurrent_vi_matching/README.ja.md) | 並立 VI VI のマッチング: 相対反応頻度が相対強化頻度に一致する | Herrnstein (1961) | `Conc(VI 180-s, VI 180-s, COD=1.5-s)` ほか 3 対 | `python examples/concurrent_vi_matching/run.py` | 相対強化頻度に対する相対反応頻度（対角線付き） |
| [drl_irt](drl_irt/README.ja.md) | 低反応率分化強化: IRT が延び、反応率が下がる | Ferster & Skinner (1957) | `DRL 10-s` | `python examples/drl_irt/run.py` | IRT ヒストグラム（最初と最後の 600 秒）、IRT で色分けした累積記録 |
| [paper_procedure](paper_procedure/README.ja.md) | 公刊論文の手続きを DOI から走らせ、論文の定性的なパターンと比べる | Higa & Simm (2004) ほか 4 本 | `FI30s`（論文の Method から取り出したもの）。他の 4 本は `FR5`・`FR40`・`VI108s`・`Conc(VI1min, VI3min)` | `python examples/paper_procedure/run.py --doi 10.1016/j.beproc.2004.08.007` | 累積記録 |
| [probabilistic_reversal](probabilistic_reversal/README.ja.md) | 確率的逆転学習: ラットで見つかった向きのうち、単純な Q 学習に現れる物と現れない物 | Bari et al. (2010); Dalton et al. (2016) | なし（Python の `ProbabilisticReversal`） | `python examples/probabilistic_reversal/run.py` | 1 セッションの選択、逆転ごとの基準までの選択数 |

## 出典

- Bari, A., Theobald, D. E., Caprioli, D., Mar, A. C., Aidoo-Micah, A., Dalley, J. W., & Robbins, T. W. (2010). Serotonin modulates sensitivity to reward and negative feedback in a probabilistic reversal learning task in rats. *Neuropsychopharmacology*, *35*(6), 1290–1301. https://doi.org/10.1038/npp.2009.233
- Dalton, G. L., Wang, N. Y., Phillips, A. G., & Floresco, S. B. (2016). Multifaceted contributions by different regions of the orbitofrontal and medial prefrontal cortex to probabilistic reversal learning. *Journal of Neuroscience*, *36*(6), 1996–2006. https://doi.org/10.1523/JNEUROSCI.3366-15.2016
- Ferster, C. B., & Skinner, B. F. (1957). *Schedules of reinforcement*. Appleton-Century-Crofts. https://doi.org/10.1037/10627-000
- Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*(3), 267–272. https://doi.org/10.1901/jeab.1961.4-267
- Higa, J. J., & Simm, L. A. (2004). Interval timing in Siamese fighting fish (*Betta splendens*). *Behavioural Processes*, *67*, 501–509. https://doi.org/10.1016/j.beproc.2004.08.007

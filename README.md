# Stock survivorship bias: a backtest with and without TWTR

A three-stock basket returned **+10.88%** from July 1 to October 27, 2022. Filtering that same starting list to stocks still observed on December 30 gave **−3.91%**. The later screen removed TWTR and lowered the measured return by **14.79 percentage points**.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HistoricalData-net/stock-survivorship-bias/blob/v1.1.0/survivorship.ipynb) [Measure survivorship bias in a US stock backtest](survivorship.ipynb). Choose **Runtime → Run all**. The notebook reads the free samples directly. No local installation or data API key is required.

[Cite this release](CITATION.md) · [BibTeX](citation.bib) · [Version 1.1.0](https://github.com/HistoricalData-net/stock-survivorship-bias/releases/tag/v1.1.0) · [DOI 10.5281/zenodo.25645699](https://doi.org/10.5281/zenodo.25645699)

[Move the screen date in Jupyter](explore.ipynb) · [Download the free stock ZIP](https://historicaldata.net/file/stocks_sample_2022H2.zip) · [Results in JSON](results.json) · [Reproduce the study](#reproduce-the-study)

![Four overlapping windows ending October 27. In each window the later membership screen lowers the measured basket return.](figure.svg)

## Where the look-ahead enters

On July 1 the sample has daily rows for KO, TSLA and TWTR. Looking at the last file date in December reveals that only KO and TSLA still have observations. Using this December information to choose holdings in July introduces hindsight **before the first return is calculated**.

| Question | Original basket | Later screen |
| --- | --- | --- |
| Which stocks qualify? | All three observed on July 1 | July stocks also observed on December 30 |
| Starting weights | ⅓ KO, ⅓ TSLA, ⅓ TWTR | ½ KO, ½ TSLA |
| Holding period | July 1 close to October 27 close | Same dates |
| Ending value per $10,000 | $11,088.34 | $9,609.23 |

The last TWTR price row is dated **October 27**. The [sample's](https://historicaldata.net/samples.html) filename reports a delisting date of **October 31**. Both portfolios stop on October 27, after 83 shared sessions and 82 close-to-close intervals. The later screen uses December only to select names. No post-trading price, cash settlement or reinvestment assumption enters the calculation.

## Why did the filtered result fall?

Let `R₂` be the equal-initial-weight return on KO and TSLA. With TWTR included, the original return is `R₃ = (2 × R₂ + R_TWTR) / 3`. The difference is therefore `R₂ − R₃ = (R₂ − R_TWTR) / 3`. TWTR outperformed the two-stock basket over this interval. Dropping it moved the return downward.

As a check, remove each stock in turn and redistribute its initial weight equally. Relative to holding all three, omitting KO changes the result by **+8.87** points, omitting TSLA by **+5.92** and omitting TWTR by **−14.79**. Only the TWTR omission corresponds to the December screen.

## Does the start date matter?

Each row starts at the close of the first observed session of the month with fresh equal weights. All end on October 27. The gap is the screened return minus the original return in percentage points, computed before rounding.

| Start in 2022 | Three stocks | December screen | Gap (pp) |
| --- | ---: | ---: | ---: |
| July 1 | +10.88% | −3.91% | −14.79 |
| August 1 | −0.01% | −15.67% | −15.67 |
| September 1 | +5.66% | −11.04% | −16.69 |
| October 3 | +8.06% | −1.03% | −9.09 |

These windows overlap and share the same delisting. They illustrate sensitivity to the start date. They do not provide four independent estimates.

## Method and limits

- Use the three individual stocks in the [HistoricalData.net sample](https://historicaldata.net/stocks.html). SPY is an ETF and supplies a reference calendar only. Check KO and TSLA against all 127 observed sessions and TWTR against the 83 shared dates.
- Read `adj_close` from each `day_by_symbol` CSV. Adjusted values account for splits and cash distributions under the [published methodology](https://historicaldata.net/methodology.html). Do not apply these adjustments twice.
- For a basket of `N` stocks, compute `100 × (sum(end_adj_close / start_adj_close) / N − 1)`. Invest equal amounts at the start, allow fractional units and hold without rebalancing. Ignore fees, taxes and slippage. Reject duplicate dates, missing sessions and invalid prices.
- The three names come from a small teaching sample selected after the fact. The original basket is a control for changing one membership rule. It does not reconstruct the US market or any index. A missing quote by itself cannot identify a delisting.

**For a larger backtest**, determine membership using information available on each decision date. Track security identifiers through symbol changes, handle terminal cash flows explicitly, and compare the result against a run using only surviving names. This case shows why the direction of the difference depends on which stocks disappear. See the [survivorship guide](https://historicaldata.net/survivorship.html) and [delistings by year](https://historicaldata.net/us-stock-delistings-by-year.html).

## Reproduce the study

Use Python 3.10+ with the standard library. Download this repository and the [10 MB sample](https://historicaldata.net/file/stocks_sample_2022H2.zip). From the repository directory, pass the path to the unopened ZIP.

```bash
python -m unittest -v
python study.py stocks_sample_2022H2.zip
```

[study.py](study.py) verifies the ZIP and four CSV hashes, recalculates [results.json](results.json) and [figure.svg](figure.svg), then checks both against the published files. Add `--write` to regenerate them locally. A changed archive fails the version check. The expected SHA-256 is recorded in the JSON and the script.

The [notebook](explore.ipynb) shows how the same $10,000 portfolio changes as the membership screen moves. If the ZIP is absent it downloads it into memory and verifies its hash.

**Source and reuse.** Data from [HistoricalData.net](https://historicaldata.net/stocks.html), US stock sample, July–December 2022. See [citation metadata](CITATION.cff). The [MIT license](LICENSE) covers the code. The data are available separately under the [data license](https://historicaldata.net/terms.html#license). No raw price series are included.

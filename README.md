# The U.S. Value Premium Since 1963

<p>
  <img alt="Python" height="28" src="https://img.shields.io/badge/Python-3776AB?logo=python&amp;logoColor=white&amp;style=plastic">
  <img alt="Jupyter" height="28" src="https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&amp;logoColor=white&amp;style=plastic">
  <img alt="pandas" height="28" src="https://img.shields.io/badge/pandas-150458?logo=pandas&amp;logoColor=white&amp;style=plastic">
  <img alt="NumPy" height="28" src="https://img.shields.io/badge/NumPy-013243?logo=numpy&amp;logoColor=white&amp;style=plastic">
  <img alt="statsmodels" height="28" src="https://img.shields.io/badge/statsmodels-3F5D7D?style=plastic">
  <img alt="Matplotlib" height="28" src="https://img.shields.io/badge/Matplotlib-11557C?style=plastic">
</p>

Value stocks are cheap relative to their book value, and growth stocks are expensive. The value premium is the return on value stocks minus the return on growth stocks. I measure it with the Fama-French HML factor over 760 months, from July 1963 to October 2026.

HML averaged 3.6% a year (Newey-West t = 2.25). Up to 1992, the year Fama and French published their study of the premium, the average was 5.1% a year. Since then, it has been 2.3%, a 55% drop.

That drop could still be chance. The 95% interval for the change is -8.9 to 3.3 points a year, so an unchanged premium is possible. Fama and French (2021) reached the same conclusion from average returns for 1963 to 2019.

[Report](https://sophia-ize-iyamu.pages.dev/assets/papers/OSI_Value_Premium_Study.pdf) | [Dashboard](https://sophia-ize-iyamu-quant.pages.dev/value-premium/) | [Notebook](value_premium_study.ipynb)

## Data

I use the monthly factors from the [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html). U.S. stocks are sorted every June into 6 portfolios by size and book-to-market. HML (high minus low) is the average return on the 2 value portfolios minus the average return on the 2 growth portfolios. Figure 1 is the calculation for October 2026.

<img alt="HML worked through for October 2026. Small and big growth firms returned 2.11% and -2.68%, and small and big value firms returned 2.61% and 4.37%. The averages are -0.29% and 3.49%, so HML is 3.78%." src="figures/fig1_example.svg" width="100%">

Past values in the library are revised. Between the files I downloaded in June and December 2026, HML changed in 375 of the 754 months from July 1963 to April 2026. The median change was 0.02 points, and the premium for those months is 3.6% a year in each file. I committed the December file as `ff_factors.csv`, so the results here can be reproduced.

## Method

The premium is 12 times the mean monthly HML return. I estimate the mean by regressing HML on a constant, with Newey-West standard errors (12 lags). They allow for autocorrelation and for volatility that changes over time.

To test for a change after 1992, I add an indicator for months from January 1993.

$$r_t = \alpha + \beta \, \text{After}_t + \varepsilon_t$$

Here $r_t$ is the HML return in month $t$, and $\beta$ is the average after 1992 minus the average up to 1992.

## Results

<img alt="Table 1. Average HML return by period, in % a year, with 95% intervals and t-statistics. Full sample 3.6 (t = 2.25). Up to 1992, 5.1 (t = 2.67). After 1992, 2.3 (t = 0.93). The change is -2.8 points (t = -0.91)." src="figures/table1_averages.svg" width="100%">

Over the full sample, the premium is significant at the 5% level. The average after 1992 has a 95% interval of -2.5% to 7.1% a year. That range includes 0 and the earlier 5.1%.

<img alt="Average HML return up to 1992 and after it, with 95% intervals, and the change between them. The interval for the change is -8.9 to 3.3 points a year and includes 0." src="figures/fig2_change.svg" width="100%">

The change is -2.8 points a year (t = -0.91). HML is so volatile that this test has little power. A decline would have to be about 8.7 points a year for an 80% chance of detection.

I repeated the test for all 192 split months from January 1985 to December 2000. The t-statistics are between -1.46 and -0.19, so the result doesn't depend on the 1992 date.

<img alt="3 panels from 1963 to 2026. $1 compounded at the HML return peaks at $9.76 in December 2006. The 10-year average has a low of -6.0% in May 2020 and is near 0 in October 2026. The largest drawdown is -58%, in September 2020." src="figures/fig3_history.svg" width="100%">

The years after 1992 are uneven. HML averaged 7.0% a year from 1993 to 2006, then -5.3% from 2007 to 2020. The average since January 2021 is 9.0%, but 70 months are too few for a precise estimate.

\$1 compounded at the HML return lost 58% from December 2006 to September 2020. In October 2026, it was still 29% below its peak.

## Expected premium

I expect the future premium to be below the full-sample 3.6% a year. McLean and Pontiff (2016) studied 97 published return predictors, and portfolio returns were 58% lower after publication. The 55% drop in HML is close to that average.

The authors of 2 studies argue that value investing isn't dead after the 2007 to 2020 loss. Arnott et al. (2021) and Israel, Laursen and Richardson (2021) trace value's losses mainly to a widening valuation gap. As value stocks became cheaper relative to growth stocks, they underperformed. Arnott et al. called value highly likely to outperform growth in the years ahead. I'd need valuation and earnings data to test these explanations.

## Limitations

- HML is the gross return on a hypothetical portfolio. An investor would pay trading costs and stock-borrowing fees, so the net return is lower.
- I chose the period dates with the full history in view. A split at January 2007, right after the index peak, has a t-statistic of -1.99. I don't count it as evidence of a decline, since I picked that date after the losses were known.
- The full-sample and 1963 to 1992 averages include the data that Fama and French (1992) studied, so they're in-sample estimates.
- The data are for U.S. stocks, and book-to-market is 1 of several measures of value.

## Reproduce

<img alt="Files and steps. The data library file is saved as ff_factors.csv, then used in value_premium_study.ipynb, then make_figures.py draws the figures." src="figures/fig4_pipeline.svg" width="100%">

```bash
git clone https://github.com/sophia-ize-iyamu/value-premium-study.git
cd value-premium-study
pip install -r requirements.txt
jupyter notebook value_premium_study.ipynb
python make_figures.py
```

The notebook is committed with its outputs, so you can read it on GitHub without running it. For the newest library file, set `LATEST = True` in the 1st code cell. The results will then differ from this page.

## References

- Arnott, R., Harvey, C., Kalesnik, V. and Linnainmaa, J. (2021). Reports of Value's Death May Be Greatly Exaggerated. *Financial Analysts Journal* 77(1), 44-67.
- Fama, E. and French, K. (1992). The Cross-Section of Expected Stock Returns. *Journal of Finance* 47(2), 427-465.
- Fama, E. and French, K. (1993). Common Risk Factors in the Returns on Stocks and Bonds. *Journal of Financial Economics* 33(1), 3-56.
- Fama, E. and French, K. (2021). The Value Premium. *Review of Asset Pricing Studies* 11(1), 105-121.
- Israel, R., Laursen, K. and Richardson, S. (2021). Is (Systematic) Value Investing Dead? *Journal of Portfolio Management* 47(2), 38-62.
- Kenneth R. French Data Library, F-F Research Data Factors and 6 Portfolios Formed on Size and Book-to-Market (monthly), files for October 2026. The data are copyright Eugene F. Fama and Kenneth R. French.
- McLean, R. D. and Pontiff, J. (2016). Does Academic Research Destroy Stock Return Predictability? *Journal of Finance* 71(1), 5-32.

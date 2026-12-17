# Bank Term Deposit Campaign Analysis

**Question:** which clients should the bank call, and how many times?

![Dashboard](../images/bank-dashboard.png)

## Findings
1. Overall conversion is 11.7% (45,211 clients).
2. Clients whose previous campaign succeeded convert at 64.7%.
3. Conversion falls from 14.6% with one call to 5.3% with seven or more.

**Recommendation:** call past successful clients first, and test a limit on repeat calls.

## Files
- `analysis.ipynb`: data checks, analysis and conclusions
- `app.py`: interactive Streamlit dashboard (styling in `style.css`)
- `bank-full.csv`: [UCI Bank Marketing dataset](https://archive.ics.uci.edu/dataset/222/bank+marketing)

## Run
```
pip install -r requirements.txt
streamlit run app.py
```

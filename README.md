# Pension Funding Monitor

Compares a pension scheme's assets with the present value of the pensions it has promised, then tests what happens when markets move.

- **Funding level** and surplus or deficit
- **Scenarios**: interest rates up or down 1%, higher inflation, a 25% fall in equities, and rates and equities falling together
- **Hedge ratio**: how much of the interest rate risk in the liabilities is offset by the bonds

Results go to an Excel report with a chart.

## Run it

```bash
pip install -r requirements.txt
python funding.py
pytest -q
```

The scheme is made up. Bond values use a duration approximation, which is less exact for large rate moves.

## Stack

Python (pandas, NumPy), Excel (XlsxWriter)

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.stats.proportion import proportion_confint

OUTCOMES = ['H', 'D', 'A'] # home win, draw, away win
METHODS = ['P', 'OR', 'Shin', 'Power'] # proportional, odds ratio, Shin, power devig
PRICE_BANDS = {'heavy favourite': 0.70, 'favourite': 0.50, 'even': 0.30} 
# outcome probability classification; below 0.30 = longshot

def stats_reliability(df, outcome, book, devig_type, n_bins=10):
    # binned predicted vs observed frequency for one outcome, book and devig method
    col = f'{devig_type}{book}{outcome}'
    if col not in df.columns:
        raise KeyError(f"{col} not in dataframe - check book/devig_type spelling")
    d = pd.DataFrame({
        'predicted': df[col],
        'actual': (df['Outcome'] == outcome).astype(int),  # 1 if the outcome happened
    }).dropna(subset=['predicted'])  # matches without quotes from this book are skipped
    d['bin'] = pd.cut(d['predicted'], bins=np.linspace(0, 1, n_bins + 1))
    stats = d.groupby('bin', observed=True).agg(pred=('predicted', 'mean'),
                                                obs=('actual', 'mean'),
                                                n=('actual', 'size'),
                                                hits=('actual', 'sum'))
    # Wilson confidence intervals - valid also in sparse bins
    stats['lo'], stats['hi'] = proportion_confint(stats['hits'], stats['n'], method='wilson')
    return stats


def bs(stats):
    # Murphy decomposition of the Brier score: BS = Reliability - Resolution + Uncertainty
    N = stats['n'].sum()
    y_bar = stats['hits'].sum() / N
    rel = (stats['n'] * (stats['pred'] - stats['obs']) ** 2).sum() / N
    res = (stats['n'] * (stats['obs'] - y_bar) ** 2).sum() / N
    unc = y_bar * (1 - y_bar)
    return rel - res + unc, rel, res, unc


def print_bs(stats):
    score, rel, res, unc = bs(stats)
    print("BS = Reliability - Resolution + Uncertainty")
    print(f"{score:.5f} = {rel:.5f} - {res:.5f} + {unc:.5f}")


def plot_reliability(stats, outcome, book, devig_type, ax=None):
    # calibration curve with Wilson intervals; point size ~ number of matches in the bin
    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 6))
    asymmetric_error = [stats['obs'] - stats['lo'], stats['hi'] - stats['obs']]
    ax.scatter(stats['pred'], stats['obs'], s=stats['n'] / 50)
    ax.errorbar(stats['pred'], stats['obs'], yerr=asymmetric_error, fmt='o')
    ax.plot([0, 1], [0, 1], 'k--', lw=1)
    ax.set_title(f'Calibration curve, {book}, {outcome} outcome, {devig_type} devig')
    ax.set_xlabel('Predicted probability')
    ax.set_ylabel('Observed frequency')
    return ax

def plot_reliabilitybydevig(df, book):
    # observed-minus-predicted (bias curve) for each outcome, one line per devig method
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)
    for ax, outcome in zip(axes, OUTCOMES):
        for devig_type in METHODS:
            s = stats_reliability(df, outcome, book, devig_type)
            s = s[s['n'] >= 50] # small bins are mostly luck so I remove them
            ax.plot(s['pred'], s['obs'] - s['pred'], label=devig_type)
            ax.fill_between(s['pred'], s['lo'] - s['pred'], s['hi'] - s['pred'], alpha=0.15)
        ax.axhline(0, color='k', lw=1, ls='--')
        ax.set_title(outcome)
        ax.set_xlabel('Predicted probability')
    axes[0].set_ylabel('Observed-minus-Predicted frequency')
    axes[0].legend()
    fig.suptitle(f'Bias curves by devig method, {book}')
    return fig

def classify_price(p):
    # outcome probability classification
    if pd.isna(p):
        return 'Odds unavailable'
    elif p >= PRICE_BANDS['heavy favourite']:
        return 'Heavy favourite'
    elif p >= PRICE_BANDS['favourite']:
        return 'Favourite'
    elif p >= PRICE_BANDS['even']:
        return 'Even'
    else:
        return 'Longshot'
    
import pandas as pd
import numpy as np
from scipy.optimize import brentq

def book_odds(df, cols): # function returning the implied odds of the bookmaker
    for c in cols:
        df[f"Book{c}"] = 1 / df[c]

def solve_or_c(row, book): # solving for odds ratio coefficient c
    pi = [row[f'Book{book}{o}'] for o in ['H','D','A']]
    f = lambda c: sum(p / (p + c*(1-p)) for p in pi) - 1
    if any(pd.isna(pi)):
        return np.nan
    try:
        return brentq(f, 1e-6, 100)
    except ValueError:
        return np.nan

def solve_sh_z(row, book): # solving for Shin method coefficient z
    pi = [row[f'Book{book}{o}'] for o in ['H','D','A']]
    ov = row[f'{book}Overround'] / 100
    f = lambda z: sum((np.sqrt(z**2 + 4*(1-z)*(p**2/ov))-z)/(2*(1-z)) for p in pi) - 1
    if any(pd.isna(pi)):
        return np.nan
    try:
        return brentq(f, 1e-10, 0.5)
    except ValueError:
        return np.nan

def solve_p_k(row, book): # solving for power method coefficient k
    pi = [row[f'Book{book}{o}'] for o in ['H','D','A']]
    f = lambda k: sum(p**k for p in pi) - 1
    if any(pd.isna(pi)):
        return np.nan
    try:
        return brentq(f, 1.0, 3.0)
    except ValueError:
        return np.nan

def three_method_devig(devig3): # function for devigging the odds using 3 alternative methods - odds ratio, Shin, power
    devig3 = devig3.copy()
    cols = ['B365H', 'B365D', 'B365A', 'BWH', 'BWD', 'BWA'] # selected bookmaker odds to devig
    book_odds(devig3, cols)

    # loops applying odds ratio, Shin, power devigs
    for book in ['B365','BW']:
        cols = [f'Book{book}{o}' for o in ['H','D','A']]
        devig3[f'c_OR{book}'] = devig3[cols].apply(solve_or_c, axis=1, book=book)
        for o in ['H','D','A']:
            p = devig3[f'Book{book}{o}']
            devig3[f'OR{book}{o}'] = p / (p + devig3[f'c_OR{book}'] * (1 - p))
    
    for book in ['B365','BW']:
        cols = [f'Book{book}{o}' for o in ['H','D','A']] + [f'{book}Overround']
        devig3[f'z_Shin{book}'] = devig3[cols].apply(solve_sh_z, axis=1, book=book)
        for o in ['H','D','A']:
            ovcol = devig3[f'{book}Overround'] / 100
            p = devig3[f'Book{book}{o}']
            z = devig3[f'z_Shin{book}']
            devig3[f'Shin{book}{o}'] = (np.sqrt(z**2 + 4*(1-z)*(p**2/ovcol)) - z) / (2*(1-z))
            
    for book in ['B365','BW']:
        cols = [f'Book{book}{o}' for o in ['H','D','A']]
        devig3[f'k_Power{book}'] = devig3[cols].apply(solve_p_k, axis=1, book=book)
        for o in ['H','D','A']:
            p = devig3[f'Book{book}{o}']
            devig3[f'Power{book}{o}'] = p**devig3[f'k_Power{book}']

    # sanity devig checks - probabilities sum up to 1
    assert np.allclose(devig3[[f'ORB365{o}' for o in ['H','D','A']]].sum(axis=1), 1)
    assert np.allclose(devig3[[f'ShinB365{o}' for o in ['H','D','A']]].sum(axis=1), 1)
    assert np.allclose(devig3[[f'PowerB365{o}' for o in ['H','D','A']]].sum(axis=1), 1)
    
    return devig3

if __name__ == '__main__':
    devig3 = pd.read_parquet('devig.parquet')
    devigged = three_method_devig(devig3)
    devigged.to_parquet('devig3.parquet')
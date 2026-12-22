import pandas as pd
import numpy as np

def devig(df): # overround + naive devigging method function
    df = df.copy()
    df['B365Overround'] = (1 / df['B365H'] + 1 / df['B365D'] + 1 / df['B365A']) * 100
    df['BWOverround'] = (1 / df['BWH'] + 1 / df['BWD'] + 1 / df['BWA']) * 100
    df['PB365H'] = ((1 / df['B365H']) * 100) / df['B365Overround']
    df['PB365D'] = ((1 / df['B365D']) * 100) / df['B365Overround']
    df['PB365A'] = ((1 / df['B365A']) * 100) / df['B365Overround']
    df['PBWH'] = ((1 / df['BWH']) * 100) / df['BWOverround']
    df['PBWD'] = ((1 / df['BWD']) * 100) / df['BWOverround']
    df['PBWA'] = ((1 / df['BWA']) * 100) / df['BWOverround']
    devig = df[['Div', 'Date', 'HomeTeam', 'AwayTeam', 'Outcome', 'B365Overround', 'B365H', 'B365D', 'B365A', 'BWOverround', 'BWH', 'BWD', 'BWA', 'PB365H', 'PB365D', 'PB365A', 'PBWH', 'PBWD', 'PBWA', 'Season']]
    return devig

if __name__ == '__main__':
    df = pd.read_parquet('panel.parquet')
    devigged = devig(df)
    devigged.to_parquet('devig.parquet')
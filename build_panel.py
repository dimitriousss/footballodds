import glob
import pandas as pd

LEAGUES = ['EN', 'SP', 'IT', 'FR', 'DE'] # top 5 leagues (Premier League, La Liga, Serie A, Ligue 1, Bundesliga)

def scan_schemas(leagues=LEAGUES): # print unique columns availalble in all 5 leagues
    schemas = {}
    for l in leagues:
        for path in glob.glob(f'{l}/*.csv'):
            schemas[path] = set(pd.read_csv(path, nrows=0, encoding='utf-8-sig').columns)
    return schemas

COLS = ['Div', 'HomeTeam', 'AwayTeam', 'Date', 'FTR', 'B365H', 'B365D', 'B365A', 'BWH', 'BWD', 'BWA'] 
# selected matches + odds of two bookmakers (appear in all 5 leagues across most seasons)

def build_panel(league, cols=None, current_season=2006, n_seasons=20): # data cleaning function
    cols = cols or COLS
    df = pd.DataFrame()
    for n in range(n_seasons): # loop goes through each season file separately within one league and concats into one file
        new_season = pd.read_csv(f"{league}/{league.upper()[0]}1 ({n}).csv", encoding='utf-8-sig', usecols=cols)
        new_season = new_season.dropna(how='all') # drops fully empty rows
        new_season['Date'] = pd.to_datetime(new_season['Date'], dayfirst=True, format='mixed') # unified date format
        new_season['ID'] = (new_season['Div'] + '_'
                            + new_season['Date'].dt.strftime('%Y-%m-%d') + '_'
                            + new_season['HomeTeam'] + '_' + new_season['AwayTeam']) # unique per-match id
        years = f"{current_season} - {current_season+1}" # each match season identifier, marked by "start year - end year"
        new_season['Season'] = years
        dup_rows = new_season.duplicated('ID').sum() # duplicate unique match check (based on unique per-match id)
        if dup_rows > 0:
            print(f"Duplicate match count for {years} season in {league}: {dup_rows}")
        current_season += 1
        df = pd.concat([df,new_season])
    df.rename({'FTR': 'Outcome'}, axis=1, inplace=True)
    df = df.drop_duplicates('ID', keep='first') # duplicate unique match drop
    b365 = ['B365H', 'B365D', 'B365A'] 
    # b365 should be apparent in every league and match, if not - match is recored for analysis in a separate df
    mask = df[b365 + ['Outcome']].isna().any(axis=1)
    dropped = df[mask]
    df = df[~mask]
    return df, dropped

def season_matches(df): # matches per season check
    return df.groupby('Season').size()

def combined_df(leagues=LEAGUES): # concatenating all leagues into one file
    panels, drops = [], []
    for l in leagues:
        panel, dropped = build_panel(l)
        panels.append(panel)
        drops.append(dropped)
    return pd.concat(panels, ignore_index=True), pd.concat(drops, ignore_index=True)
      
if __name__ == '__main__':
    df, drop = combined_df()
    df.to_parquet('panel.parquet')
    drop.to_csv('dropped_rows.csv', index=False)
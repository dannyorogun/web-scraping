import requests
from bs4 import BeautifulSoup, Comment
import pandas as pd

def fetch_table(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")
    table = soup.find("table", {"id": "per_game_stats"})
    if table is None:
        comments = soup.find_all(string=lambda text: isinstance(text, Comment))
        for c in comments:
            if "id=\"per_game_stats\"" in c:
                table = BeautifulSoup(c, "lxml").find("table", {"id": "per_game_stats"})
                break
    return table

def parse_table(table):
    header_row = table.find("thead").find_all("tr")[-1]
    headers = ["Player"] + [th.get_text(strip=True) for th in header_row.find_all("th")][1:]

    tbody = table.find("tbody")
    rows = []
    for tr in tbody.find_all("tr"):
        if tr.get("class") and "thead" in tr.get("class"):
            continue
        player_cell = tr.find("th", {"scope": "row"})
        if player_cell is None:
            continue
        player = player_cell.get_text(strip=True)
        data_cells = [td.get_text(strip=True) for td in tr.find_all("td")]
        rows.append([player] + data_cells)
    return headers, rows

def to_dataframe(headers, rows):
    df = pd.DataFrame(rows, columns=headers)
    non_numeric = {"Player", "Pos", "Tm"}
    for col in df.columns:
        if col not in non_numeric:
            df[col] = pd.to_numeric(df[col].str.replace(",", "").replace("", "NaN"), errors="coerce")
    return df

def main():
    url = "https://www.basketball-reference.com/leagues/NBA_2025_per_game.html"
    table = fetch_table(url)
    if table is None:
        print("Could not find table on page.")
        return
    headers, rows = parse_table(table)
    df = to_dataframe(headers, rows)
    df.to_csv("nba_per_game_2025.csv", index=False)
    print("Saved nba_per_game_2025.csv — rows:", len(df))

if __name__ == "__main__":
    main()


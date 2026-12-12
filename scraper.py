"""Read-only UFCStats metadata client. Does not download or host video."""
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote

BASE = "http://ufcstats.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; OctagonArchive/1.0; +https://example.com)"
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

def soup_for(url):
    response = SESSION.get(url, timeout=20)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")

def clean(cell):
    return " ".join(cell.stripped_strings)

def href_id(url, kind):
    match = re.search(rf"/{kind}-details/([a-f0-9]+)", url or "", re.I)
    return match.group(1) if match else None

def search_fighters(query):
    url = f"{BASE}/statistics/fighters/search?query={quote(query)}"
    soup = soup_for(url)
    results = []
    table = soup.select_one("table.b-statistics__table")
    if not table:
        return results
    for row in table.select("tbody tr"):
        cells = row.find_all("td")
        if len(cells) < 10:
            continue
        link = cells[0].find("a", href=True)
        if not link:
            continue
        fid = href_id(link["href"], "fighter")
        if not fid:
            continue
        first, last = clean(cells[0]), clean(cells[1])
        nickname = clean(cells[2])
        results.append({
            "id": fid,
            "name": f"{first} {last}".strip(),
            "nickname": nickname,
            "record": f"{clean(cells[7])}-{clean(cells[8])}-{clean(cells[9])}",
            "url": f"{BASE}/fighter-details/{fid}"
        })
    return results[:40]

def get_fighter(fighter_id):
    if not re.fullmatch(r"[a-f0-9]{8,32}", fighter_id, re.I):
        return None
    url = f"{BASE}/fighter-details/{fighter_id}"
    soup = soup_for(url)
    name_el = soup.select_one(".b-content__title-highlight")
    if not name_el:
        return None
    name = clean(name_el)
    nickname_el = soup.select_one(".b-content__Nickname")
    nickname = clean(nickname_el).strip('" ') if nickname_el else ""
    profile = {}
    for item in soup.select(".b-list__box-list-item"):
        text = clean(item)
        if ":" in text:
            key, value = text.split(":", 1)
            profile[key.strip().lower()] = value.strip()
    fights = []
    table = soup.select_one("table.b-fight-details__table")
    if table:
        for row in table.select("tbody tr"):
            cells = row.find_all("td")
            # UFCStats fighter-history rows use: W/L, opponent, KD, STR,
            # TD, SUB, event/date, method, round, time.
            if len(cells) < 10:
                continue
            result = clean(cells[0])
            opponent_link = cells[1].find("a", href=True)
            opponent = clean(opponent_link) if opponent_link else clean(cells[1])
            event_cell = cells[6]
            event_link = event_cell.find("a", href=True)
            event = clean(event_link) if event_link else clean(event_cell)
            date_parts = [clean(x) for x in event_cell.select("p") if clean(x)]
            date = date_parts[-1] if date_parts else ""
            fight_link = row.find("a", href=True)
            fight_id = href_id(fight_link["href"], "fight") if fight_link else None
            method = clean(cells[7])
            fights.append({
                "id": fight_id,
                "date": date,
                "result": result,
                "opponent": opponent,
                "kd": clean(cells[2]),
                "sig_str": clean(cells[3]),
                "td": clean(cells[4]),
                "sub": clean(cells[5]),
                "event": event,
                "method": method,
                "round": clean(cells[8]),
                "time": clean(cells[9]),
                "title_fight": False,
                "stats_url": f"{BASE}/fight-details/{fight_id}" if fight_id else url
            })
    wins = sum(1 for f in fights if f["result"].upper().startswith("W"))
    losses = sum(1 for f in fights if f["result"].upper().startswith("L"))
    draws = sum(1 for f in fights if f["result"].upper().startswith("D"))
    return {
        "id": fighter_id, "name": name, "nickname": nickname,
        "record": profile.get("record", f"{wins}-{losses}-{draws}"),
        "height": profile.get("height", ""), "weight": profile.get("weight", ""),
        "reach": profile.get("reach", ""), "stance": profile.get("stance", ""),
        "dob": profile.get("dob", ""), "wins": wins, "losses": losses,
        "draws": draws, "fight_count": len(fights), "fights": fights,
        "source": url
    }

def get_fight(fight_id):
    if not re.fullmatch(r"[a-f0-9]{8,32}", fight_id, re.I):
        return None
    url = f"{BASE}/fight-details/{fight_id}"
    soup = soup_for(url)
    title = soup.select_one(".b-fight-details__fight-title")
    if not title:
        title = soup.select_one(".b-content__title-highlight")
    if not title:
        return None
    details = [clean(x) for x in soup.select(".b-fight-details__text-item")]
    return {
        "id": fight_id, "title": clean(title), "details": details,
        "source": url
    }

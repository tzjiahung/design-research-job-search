"""Keeps the "Openings" tab of the Google Sheet tracker in sync with the digest.

Signs in as a Google Cloud service account (key JSON in SHEET_SA_KEY) that the sheet
(ID in SHEET_ID, kept secret because this repo is public) is shared with. Each run adds new jobs at the top, refreshes the rest and marks jobs whose
listing disappeared as Closed (and reopens them if they come back; a job the user closed
stays closed). A closed job that is posted anew (see is_repost) gets a new row instead. "Interest", "Application", "Applied on" and "Notes" belong to the user
and are never written, so rows can be sorted or filtered freely: rows are matched by the
hidden Key, and columns by their header, so the user can add or move columns too. A sort
must move whole rows, Key included: the filter is kept spanning every column, and a run
stops without writing if a row's Key doesn't match its Company.
"""
import datetime
import json
import os
import re
import urllib.parse

import config

from jobdigest import fetch_json, plain_name

API = "https://sheets.googleapis.com/v4/spreadsheets"
TAB = "Openings"
HEADERS = ["Status", "Interest", "Application", "Applied on", "Company", "Industry", "Title", "Region", "Locations",
           "Sponsorship", "Degree", "Posted", "Via", "First seen", "Last seen", "Closed on", "Notes", "Key", "Sources",
           "Closed by"]
COL = {h: i for i, h in enumerate(HEADERS)}  # the layout set_up() creates
DROPDOWNS = {"Interest": ["Interested", "Not interested"],
             "Application": ["Saved", "Applied", "Interviewing", "Rejected", "Offer"]}
# Alert emails just stop mentioning a job, so they can't tell us it closed.
UNCHECKABLE = {"email alerts"}
# Sources whose links are different in every email, so they can't identify a posting.
UNSTABLE_LINKS = {"Handshake", "Lenny's Jobs"}
# A closed job listed under another link counts as a repost only after this many days:
# job boards sometimes relist the same job under a new link.
REPOST_DAYS = 30
USER_OWNED = {"Interest", "Application", "Applied on", "Notes"}
# Columns added after the sheet was made: filled in when the sheet has them.
OPTIONAL = {"Degree"}


INDUSTRY = {plain_name(c): ind for ind, cos in config.INDUSTRIES.items() for c in cos}


def token():
    from google.oauth2 import service_account  # only needed when the sheet is set up
    from google.auth.transport.requests import Request
    creds = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["SHEET_SA_KEY"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets"])
    creds.refresh(Request())
    return creds.token


class Sheet:
    def __init__(self):
        self.base = f"{API}/{os.environ['SHEET_ID']}"
        self.auth = {"Authorization": f"Bearer {token()}"}

    def get(self, path, **params):
        return fetch_json(f"{self.base}{path}?{urllib.parse.urlencode(params, doseq=True)}",
                          headers=self.auth)

    def update(self, requests):
        if requests:
            fetch_json(f"{self.base}:batchUpdate", {"requests": requests}, headers=self.auth)


def text(value, link=None):
    cell = {"userEnteredValue": {"stringValue": value}}
    if link:
        cell["textFormatRuns"] = [{"startIndex": 0, "format": {"link": {"uri": link}}}]
    return cell


def links(by_source):
    names, runs, at = list(by_source), [], 0
    for name in names:
        runs.append({"startIndex": at, "format": {"link": {"uri": by_source[name]}}})
        runs.append({"startIndex": at + len(name), "format": {}})
        at += len(name) + 3
    value = " · ".join(names)
    return {"userEnteredValue": {"stringValue": value},
            "textFormatRuns": [r for r in runs if r["startIndex"] < len(value)]}


def row_links(sheet, col):
    """{Key: {source: link}} as the sheet has them now, from the Via column."""
    def column(h):
        letter = chr(ord("A") + col[h]) if col[h] < 26 else "A" + chr(ord("A") + col[h] - 26)
        return f"{TAB}!{letter}:{letter}"

    data = sheet.get("", ranges=[column("Via"), column("Key")],
                     fields=",".join(f"sheets.data.rowData.values.{f}" for f in
                                     ("formattedValue", "hyperlink", "textFormatRuns")))
    via, keys = ([(r.get("values") or [{}])[0] for r in d.get("rowData", [])]
                 for d in data["sheets"][0]["data"])
    out = {}
    for cell, key in zip(via, keys):
        names = cell.get("formattedValue", "").split(" · ")
        uris = ([cell["hyperlink"]] if cell.get("hyperlink") else
                [r["format"]["link"]["uri"] for r in cell.get("textFormatRuns", [])
                 if r.get("format", {}).get("link", {}).get("uri")])
        if key.get("formattedValue") and len(names) == len(uris):
            out[key["formattedValue"]] = dict(zip(names, uris))
    return out


def stable(by_source):
    return {s: u for s, u in by_source.items() if s not in UNSTABLE_LINKS}


def same_posting(a, b):
    """Whether two links lead to the same posting: equal, or sharing a posting ID (a long
    number or a UUID), since sites change the rest of a link now and then."""
    def ids(url):
        return set(re.findall(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|[0-9a-f]{20,}|\d{5,}",
                              url.lower()))
    return a == b or bool(ids(a) & ids(b))


def listed_as(links, others):
    """True if any of a job's `links` is a posting in `others`, False if a source they
    share now has another one, None if there's nothing to compare."""
    links, others = stable(links), stable(others)
    if any(same_posting(a, b) for a in links.values() for b in others.values()):
        return True
    return False if links.keys() & others.keys() else None


def title_year(title):
    return max(re.findall(r"\b20\d\d\b", title), default="")


def parse_day(value):
    """The "Closed on" date, however the sheet shows it, or None."""
    for form in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            return datetime.datetime.strptime(value.strip(), form).date()
        except ValueError:
            pass


def is_repost(job, title, closed_on, links, earlier, today):
    """Whether `job` is a new opening of a closed one: its title has a later year, or it
    has another posting link and the old one closed at least REPOST_DAYS ago. `links` are
    the closed row's, `earlier` those of any older rows for the same job, so an old
    listing that resurfaces isn't taken for a new one."""
    if any(listed_as(job["links"], old) for old in [links, *earlier]):
        return False
    if title_year(title) and title_year(job["title"]) > title_year(title):
        return True
    closed = parse_day(closed_on)
    return (listed_as(job["links"], links) is False and closed is not None
            and (datetime.date.fromisoformat(today) - closed).days >= REPOST_DAYS)


def write(sheet_id, row, cells):
    """updateCells for each run of consecutive bot-owned columns in `cells` ({col: cell})."""
    out, cols = [], sorted(cells)
    while cols:
        run = [cols.pop(0)]
        while cols and cols[0] == run[-1] + 1:
            run.append(cols.pop(0))
        out.append({"updateCells": {
            "start": {"sheetId": sheet_id, "rowIndex": row, "columnIndex": run[0]},
            "rows": [{"values": [cells[c] for c in run]}],
            "fields": "userEnteredValue,textFormatRuns"}})
    return out


def dropdown(options):
    return {"condition": {"type": "ONE_OF_LIST",
                          "values": [{"userEnteredValue": v} for v in options]},
            "showCustomUi": True}


def add_dropdowns(sheet_id, col, count):
    """Dropdowns for the `count` new rows at the top: inserted rows don't get them from
    their neighbours. Touches only the dropdown, never a cell's value."""
    return [{"updateCells": {
        "start": {"sheetId": sheet_id, "rowIndex": 1, "columnIndex": col[h]},
        "rows": [{"values": [{"dataValidation": dropdown(options)}]}] * count,
        "fields": "dataValidation"}} for h, options in DROPDOWNS.items() if h in col]


def set_up(sheet, tabs):
    """Turn the first tab (or a new one) into the Openings tab, once."""
    first = tabs[0]["properties"]
    empty = not sheet.get(f"/values/{urllib.parse.quote(first['title'])}!A1:Z2").get("values")
    if empty:
        sid = first["sheetId"]
        reqs = [{"updateSheetProperties": {"properties": {"sheetId": sid, "title": TAB},
                                           "fields": "title"}}]
    else:
        sid = max(t["properties"]["sheetId"] for t in tabs) + 1
        reqs = [{"addSheet": {"properties": {"sheetId": sid, "title": TAB, "index": 0}}}]
    reqs += [
        {"updateCells": {"start": {"sheetId": sid, "rowIndex": 0, "columnIndex": 0},
                         "rows": [{"values": [
                             dict(text(h), userEnteredFormat={"textFormat": {"bold": True}})
                             for h in HEADERS]}],
                         "fields": "userEnteredValue,userEnteredFormat.textFormat.bold"}},
        {"updateSheetProperties": {"properties": {"sheetId": sid,
                                                  "gridProperties": {"frozenRowCount": 1}},
                                   "fields": "gridProperties.frozenRowCount"}},
        {"updateDimensionProperties": {  # Key, Sources and Closed by are for the script
            "range": {"sheetId": sid, "dimension": "COLUMNS",
                      "startIndex": COL["Key"], "endIndex": len(HEADERS)},
            "properties": {"hiddenByUser": True}, "fields": "hiddenByUser"}},
        *({"setDataValidation": {
            "range": {"sheetId": sid, "startRowIndex": 1, "startColumnIndex": COL[h],
                      "endColumnIndex": COL[h] + 1},
            "rule": dropdown(options)}} for h, options in DROPDOWNS.items()),
        {"setBasicFilter": {"filter": {"range": {"sheetId": sid, "startRowIndex": 0,
                                                 "startColumnIndex": 0,
                                                 "endColumnIndex": len(HEADERS)}}}},
    ]
    sheet.update(reqs)
    return sid


def sync(jobs, failed, seen, today):
    """Bring the Openings tab up to date. `jobs` are the merged open jobs from this run
    (undergrad- and PhD-only ones included: Status is about the posting, Degree about
    the fit); `failed` names the boards that couldn't be read (their jobs are left as
    they are). Returns the counts and the Keys of reposted jobs."""
    from jobdigest import primary_link
    sheet = Sheet()
    tabs = sheet.get("", fields="sheets.properties,sheets.basicFilter")["sheets"]
    sid = next((t["properties"]["sheetId"] for t in tabs if t["properties"]["title"] == TAB),
               None)
    if sid is None:
        sid = set_up(sheet, tabs)
    header, *rows = sheet.get(f"/values/{TAB}").get("values", [[]])
    missing = [h for h in HEADERS if h not in header and h not in USER_OWNED | OPTIONAL]
    if missing:
        raise RuntimeError(f"sheet is missing columns: {', '.join(missing)}")
    col = {h: i for i, h in enumerate(header)}
    rows = [r + [""] * (len(header) - len(r)) for r in rows]
    misplaced = [i + 2 for i, r in enumerate(rows)
                 if r[col["Key"]] and not key_fits(r[col["Key"]], r[col["Company"]])]
    if misplaced:  # writing now would put jobs' details on the wrong rows
        raise RuntimeError(
            f"{len(misplaced)} rows' hidden Key doesn't match their Company (rows "
            f"{', '.join(map(str, misplaced[:10]))}{'…' if len(misplaced) > 10 else ''}). "
            "Columns A–O were probably sorted or moved without the hidden Key columns. "
            "The sheet wasn't updated; fix the Keys (or undo the sort) first.")
    where = {r[col["Key"]]: i + 1 for i, r in enumerate(rows) if r[col["Key"]]}

    old_links = row_links(sheet, col)
    earlier = {}  # links on the rows of earlier openings, by the Key they had
    for key in where:
        if "|closed " in key:
            earlier.setdefault(key.split("|closed ")[0], []).append(old_links.get(key, {}))
    undated = {i for i in where.values()
               if rows[i - 1][col["Status"]] == "Closed" and not rows[i - 1][col["Closed on"]].strip()}
    for i in undated:  # closed by the user: start the repost clock when we first see it
        rows[i - 1][col["Closed on"]] = today

    reposts = {}  # Key -> when the earlier opening closed
    for j in jobs:
        row = rows[where[j["key"]] - 1] if j["key"] in where else None
        if row and row[col["Status"]] == "Closed" and is_repost(
                j, row[col["Title"]], row[col["Closed on"]], old_links.get(j["key"], {}),
                earlier.get(j["key"], []), today):
            reposts[j["key"]] = row[col["Closed on"]]

    new = [j for j in jobs if j["key"] not in where or j["key"] in reposts]
    first_seen = lambda j: today if j["key"] in reposts else seen.get(j["key"], today)
    newest = lambda j: j["posted"] or first_seen(j)
    new.sort(key=newest, reverse=True)
    shift = len(new)  # new rows go in at the top, pushing the rest down
    reqs = []
    if new:
        reqs.append({"insertDimension": {"range": {"sheetId": sid, "dimension": "ROWS",
                                                   "startIndex": 1, "endIndex": 1 + shift}}})
        reqs += add_dropdowns(sid, col, shift)

    def cells(j, first_seen):
        return {col["Status"]: text("Open"), col["Closed by"]: text(""), col["Company"]: text(j["company"]),
                col["Title"]: text(j["title"], primary_link(j)),
                col["Region"]: text(", ".join(j["regions"])),
                col["Locations"]: text("; ".join(j["locations"])),
                col["Sponsorship"]: text(j["sponsorship"]),
                **({col["Degree"]: text(j.get("degree") or "Not stated")} if "Degree" in col else {}),
                col["Posted"]: text(j["posted"] or ""), col["Via"]: links(j["links"]),
                col["First seen"]: text(first_seen), col["Last seen"]: text(today),
                col["Closed on"]: text(""), col["Key"]: text(j["key"]),
                col["Sources"]: text(", ".join(sorted(j["tasks"]))),
                **({col["Industry"]: text(INDUSTRY[plain_name(j["company"])])}
                   if plain_name(j["company"]) in INDUSTRY else {})}

    for i, j in enumerate(new):
        update = cells(j, first_seen(j))
        if j["key"] in reposts and "Notes" in col:  # only ever written on a brand-new row
            update[col["Notes"]] = text(
                f"Possible repost, earlier one closed {reposts[j['key']]}")
        reqs += write(sid, 1 + i, update)
    for key, closed_on in reposts.items():  # the new row takes over the Key
        reqs += write(sid, where[key] + shift, {col["Key"]: text(f"{key}|closed {closed_on}")})
    for i in undated:
        reqs += write(sid, i + shift, {col["Closed on"]: text(today)})
    reopened = closed = 0
    open_keys = {j["key"] for j in jobs}
    for j in jobs:
        if j["key"] in where and j["key"] not in reposts:
            row = rows[where[j["key"]] - 1]
            links_now = old_links.get(j["key"], {})
            if (any(listed_as(j["links"], old) for old in earlier.get(j["key"], []))
                    and not listed_as(j["links"], links_now)):
                continue  # an earlier opening's listing again; keep the current one's details
            update = cells(j, row[col["First seen"]])
            if row[col["Status"]] != "Open":
                if row[col["Closed by"]] == "digest":
                    reopened += 1
                else:  # the user closed it; leave that be
                    for h in ("Status", "Closed on", "Closed by"):
                        del update[col[h]]
                    if stable(links_now):  # keep the closed posting's, to spot a repost
                        del update[col["Title"]], update[col["Via"]]
            if ("Degree" in col and not j.get("degree")
                    and row[col["Degree"]] not in ("", "Not stated")):
                del update[col["Degree"]]  # this run couldn't tell; keep what we knew
            reqs += write(sid, where[j["key"]] + shift, update)
    failed = set(failed)
    for key, i in where.items():
        row = rows[i - 1]
        if key in open_keys or row[col["Status"]] != "Open":
            continue
        tasks = set(filter(None, row[col["Sources"]].split(", ")))
        if tasks & failed or tasks <= UNCHECKABLE:
            continue
        reqs += write(sid, i + shift, {col["Status"]: text("Closed"),
                                       col["Closed on"]: text(today),
                                       col["Closed by"]: text("digest")})
        closed += 1
    reqs += widen_filter(tabs, sid, len(header))
    sheet.update(reqs)
    return {"added": len(new), "reopened": reopened, "closed": closed,
            "reposts": sorted(reposts)}


def key_fits(key, company):
    """Whether a row's Key belongs to the company on that row. A Key keeps the company
    it was made with (see jobdigest.title_key), allowing for aliases and SAME_JOBS."""
    from jobdigest import norm
    name = norm(company)
    name = config.COMPANY_ALIASES.get(name, name)
    ok = {name} | {new.split("|")[0] for old, new in config.SAME_JOBS.items()
                   if old.split("|")[0] == name}
    return key.split("|")[0] in ok


def widen_filter(tabs, sid, width):
    """The sheet's filter must span every column, hidden Key columns included: sorting
    with a filter on A–O alone moves those columns but leaves Key behind (2026-12-04).
    Applied last, and without the sort order, so it doesn't re-sort the rows."""
    tab = next(t for t in tabs if t["properties"]["sheetId"] == sid)
    f = tab.get("basicFilter")
    if not f or f["range"].get("endColumnIndex", width) >= width:
        return []
    rng = {"sheetId": sid, "startRowIndex": f["range"].get("startRowIndex", 0),
           "startColumnIndex": 0, "endColumnIndex": width}
    return [{"setBasicFilter": {"filter": {"range": rng,
                                           "filterSpecs": f.get("filterSpecs", [])}}}]

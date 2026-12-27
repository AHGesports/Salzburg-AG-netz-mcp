"""Read only the documented Salzburg Netz profile endpoint; no credential storage."""
import csv, io, json, re, urllib.request, urllib.error
from datetime import datetime, timedelta
from decimal import Decimal
FIELDS = ("date","time","utc_offset","obis","kWh","quality_code")

def request(key, customer, point, start, end):
    if not re.fullmatch(r"1[0-9]{7}", customer):
        raise ValueError("Check the 8-digit Salzburg Netz customer number starting with 1.")
    if not re.fullmatch(r"(?:AT00[A-Z0-9]{29}|003[0-9]{7})", point):
        raise ValueError("Expected 33-character AT00... or 10-digit 003... number.")
    if not key or not key.isascii() or any(c.isspace() for c in key):
        raise ValueError("Enter only the API key without the Bearer prefix.")
    payload=dict(GPNR=customer, ZP=point, AB=start.isoformat(), BIS=end.isoformat(), FORMAT="csv")
    # urllib honors the host's configured HTTPS_PROXY and system CA trust.
    # Refuse redirects, so the bearer key stays scoped to the documented API.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    opener = urllib.request.build_opener(NoRedirect())
    req = urllib.request.Request("https://api.salzburgnetz.at/api/v1/profile",
        data=json.dumps(payload).encode("utf-8"), method="POST",
        headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
    try:
        with opener.open(req, timeout=60) as response:
            if not 200 <= response.status < 300: raise ValueError(f"Salzburg Netz HTTP {response.status}.")
            raw=response.read(12_000_001)
            if len(raw)>12_000_000: raise ValueError("Try a shorter range.")
            return raw
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise ValueError("Salzburg Netz daily request limit exceeded. Wait until the provider permits new requests; no automatic retries.") from None
        raise ValueError(f"Salzburg Netz HTTP {e.code}. Check key, permissions, dates and identifiers.") from None
    except urllib.error.URLError:
        raise ValueError("Could not reach the Salzburg Netz API through the configured network.") from None

def clean(raw):
    try: content=raw.decode("utf-8-sig")
    except UnicodeDecodeError: content=raw.decode("cp1252")
    reader=csv.reader(io.StringIO(content),delimiter=";")
    for line in reader:
        h=[s.strip().casefold() for s in line]
        if all(s in h for s in ["datum","uhrzeit","wert","einheit","obis"]): break
    else: raise ValueError("No compatible Salzburg Netz CSV header. Try the portal export.")
    result=[]
    points=set()
    for line in reader:
        if not any(s.strip() for s in line): continue
        row=dict(zip(h,[s.strip() for s in line]))
        points.add(row.get('zählpunktbezeichnung',''))
        if len(points)>1: raise ValueError("Export one meter at a time.")
        if row.get("einheit","").casefold()!="kwh": continue
        try:
            d=row["datum"]
            d=datetime.strptime(d,"%d.%m.%Y" if "." in d else "%Y-%m-%d").date()
            clock=row["uhrzeit"] or "00:00"
            if clock in ("24:00","24:00:00"):
                d+=timedelta(days=1)
                clock="00:00"
            clock=datetime.strptime(clock,"%H:%M:%S" if clock.count(":")==2 else "%H:%M").time()
            value=row["wert"].replace(",",".")
            if value and not re.fullmatch(r"-?\d{1,9}(?:\.\d{1,20})?",value): raise ValueError
            obis=row["obis"]
            if not re.fullmatch(r"[0-9][0-9:.* -]{0,20}(?:P\.\d+)?",obis): raise ValueError
            off=row.get("utc","")
            if off and not re.fullmatch(r"[+-]?\d{1,2}(?::?00)?",off): raise ValueError
            q=re.search(r"\(([A-Za-z]\d{1,3})\)\s*$",row.get("qualität beschreibung",""))
            result.append((d.isoformat(),clock.isoformat(),off,obis,
                           str(Decimal(value)) if value else "",q[1] if q else ""))
        except (KeyError,ValueError):
            raise ValueError(f"Unexpected CSV format at line {reader.line_num}. No update made.") from None
    if not result:
        raise ValueError("No kWh values were available. Check the date range and meter setting.")
    return result

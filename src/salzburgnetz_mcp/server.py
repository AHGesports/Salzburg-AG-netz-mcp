"""One private local process for one user's meter."""
import os
import re
import threading
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from .provider import request, clean, FIELDS

app = FastMCP("Salzburg Netz Electricity", instructions="Independent read-only meter analysis for Salzburg Netz network users, including Salzburg AG electricity customers. This does not access Salzburg AG billing or tariffs.")
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False,
                       idempotentHint=True, openWorldHint=True)
VIE = ZoneInfo("Europe/Vienna")
CACHE = []
LOCK = threading.Lock()
RATE_LIMIT_UNTIL = 0

def as_date(s):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        raise ValueError("Use YYYY-MM-DD.")
    return date.fromisoformat(s)

def validate(start,end):
    a,b=as_date(start),as_date(end)
    if a>b or (b-a).days>365 or b>=datetime.now(VIE).date():
        raise ValueError("Choose up to 366 completed local calendar days through yesterday.")
    return a,b

def records(start,end):
    global RATE_LIMIT_UNTIL
    a,b=validate(start,end)
    with LOCK:
        now=time.monotonic()
        CACHE[:] = [c for c in CACHE if now-c[0]<900]
        for _,lo,hi,rows in CACHE:
            if lo<=a<=b<=hi:
                return [r for r in rows if start<=r["date"]<=end]
        if now<RATE_LIMIT_UNTIL:
            raise ValueError("Provider rate-limit cooldown; retry later.")
        k,c,p=(os.environ.get(x,"") for x in
               ("SALZBURG_API_KEY","SALZBURG_CUSTOMER","SALZBURG_METER"))
        if not (k and c and p):
            raise ValueError("Set your own SALZBURG_API_KEY, SALZBURG_CUSTOMER and SALZBURG_METER in the host's secure configuration.")
        try:
            raw=request(k,c,p,a,b)
        except ValueError as e:
            if "daily request limit" in str(e):
                RATE_LIMIT_UNTIL=now+3600
            raise
        # Provider data can include the next day's midnight. Preserve its date and
        # omit records outside the requested local dates; report interval coverage.
        try:
            rows=[dict(zip(FIELDS,r)) for r in clean(raw)]
        except (ValueError,TypeError):
            raise ValueError("Unsupported profile format or no readings returned.") from None
        CACHE.append((now,a,b,rows))
        if len(CACHE)>4: CACHE.pop(0)
        return [r for r in rows if start<=r["date"]<=end]

def expected_intervals(day):
    d=as_date(day)
    a=datetime.combine(d,datetime.min.time(),tzinfo=VIE).astimezone(timezone.utc)
    b=datetime.combine(d+timedelta(days=1),datetime.min.time(),tzinfo=VIE).astimezone(timezone.utc)
    return int((b-a).total_seconds()//900)

def aggregate(rows):
    groups=defaultdict(list)
    for r in rows:
        groups[r["date"],r["obis"]].append(r)
    result=[]
    for (d,code),members in sorted(groups.items()):
        valid=[Decimal(r["kWh"]) for r in members if r["kWh"]]
        times={(r["time"],r["utc_offset"]) for r in members}
        duplicates=len(members)-len(times)
        expected=expected_intervals(d)
        result.append(dict(date=d,obis=code,kWh=str(sum(valid)) if valid and not duplicates else None,
                           readings=len(valid),blank_rows=len(members)-len(valid),
                           duplicate_times=duplicates,expected_quarter_hours=expected,
                           quarter_hour_count_matches=len(valid)==expected and
                           not duplicates and len(members)==len(valid)))
    return result

@app.tool(annotations=READ)
def meter_status()->dict:
    """Check local setup presence without fetching an account or exposing any secret."""
    return {"configured":all(bool(os.environ.get(x)) for x in
            ("SALZBURG_API_KEY","SALZBURG_CUSTOMER","SALZBURG_METER")),
            "authenticated_read_verified":False,
            "note":"Use daily_usage for completed dates to verify access."}

@app.tool(annotations=READ)
def daily_usage(start:str,end:str)->dict:
    """Daily reported kWh per separate OBIS register. Inclusive completed YYYY-MM-DD dates in Austria, up to 366 days. Check coverage and duplicates; do not combine registers."""
    rows=aggregate(records(start,end))
    return {"start":start,"end":end,"reported":rows,
            "expected_days":(as_date(end)-as_date(start)).days+1,
            "note":"Partial sums are not full-day totals. A duplicate day has no total. Daily-resolution meters need different coverage checks. Never combine OBIS registers."}

@app.tool(annotations=READ)
def day_readings(day:str)->dict:
    """Read one completed local day's reported readings, including UTC offset and quality code."""
    return {"day":day,"readings":records(day,day)}

@app.tool(annotations=READ)
def period_summary(start:str,end:str)->dict:
    """Reported kWh by separate OBIS register across completed dates. Includes coverage diagnostics; not necessarily complete, and not a bill."""
    groups=defaultdict(list)
    for row in aggregate(records(start,end)): groups[row["obis"]].append(row)
    expected=(as_date(end)-as_date(start)).days+1
    result=[]
    for obis,days in sorted(groups.items()):
        values=[Decimal(d["kWh"]) for d in days if d["kWh"] is not None]
        result.append({"obis":obis,"kWh":str(sum(values)) if values else None,
                       "days_with_values":len(values),"missing_or_excluded_days":expected-len(values),
                       "blank_rows":sum(d["blank_rows"] for d in days),
                       "duplicate_times":sum(d["duplicate_times"] for d in days),
                       "days_matching_quarter_hour_count":sum(d["quarter_hour_count_matches"] for d in days)})
    return {"start":start,"end":end,"expected_days":expected,"registers":result,
            "note":"Sum of reported nonduplicate days only. Use with coverage checks. Do not mix import and export or other OBIS registers."}

def main():
    app.run(transport="stdio")

if __name__=="__main__": main()

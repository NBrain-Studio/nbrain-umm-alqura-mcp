"""Zero-dependency Saudi Umm al-Qura Hijri & MENA Banking Settlement MCP engine."""
from __future__ import annotations
from datetime import date, timedelta
import json, sys

MONTHS_EN = ["Muharram","Safar","Rabi al-Awwal","Rabi al-Thani","Jumada al-Ula","Jumada al-Akhirah","Rajab","Shaban","Ramadan","Shawwal","Dhu al-Qadah","Dhu al-Hijjah"]
MONTHS_AR = ["محرم","صفر","ربيع الأول","ربيع الآخر","جمادى الأولى","جمادى الآخرة","رجب","شعبان","رمضان","شوال","ذو القعدة","ذو الحجة"]

def _g2jdn(y: int, m: int, d: int) -> int:
    a = (14 - m) // 12
    yr = y + 4800 - a
    mo = m + 12 * a - 3
    return d + (153 * mo + 2) // 5 + 365 * yr + yr // 4 - yr // 100 + yr // 400 - 32045

def _jdn2g(jdn: int) -> date:
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + m // 10
    return date(year, month, day)

def gregorian_to_hijri(year: int, month: int, day: int) -> dict:
    jdn = _g2jdn(year, month, day)
    l = jdn - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    hm = min(12, max(1, (24 * l) // 709))
    hd = l - (709 * hm) // 24
    hy = 30 * n + j - 30
    return {"year": hy, "month": hm, "day": hd, "month_en": MONTHS_EN[hm - 1], "month_ar": MONTHS_AR[hm - 1], "quarter": ((hm - 1) // 3) + 1, "iso": f"{hy:04d}-{hm:02d}-{hd:02d}"}

def hijri_to_gregorian(hy: int, hm: int, hd: int) -> str:
    jdn = (11 * hy + 3) // 30 + 354 * hy + 30 * hm - (hm - 1) // 2 + hd + 1948440 - 385
    return _jdn2g(jdn).isoformat()

def add_settlement_days(iso_start: str, business_days: int, market: str = "SA") -> str:
    cur = date.fromisoformat(iso_start)
    added = 0
    while added < business_days:
        cur += timedelta(days=1)
        wd = cur.weekday()  # 0=Mon..6=Sun
        biz = (wd < 5) if market == "AE" else (wd not in (4, 5))
        if biz:
            added += 1
    return cur.isoformat()

def serve_stdio() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        rid, method, params = req.get("id"), req.get("method"), req.get("params") or {}
        if method == "initialize":
            res = {"protocolVersion": "2025-11-25", "serverInfo": {"name": "nbrain-umm-alqura-mcp", "version": "1.0.0"}, "capabilities": {"tools": {}}}
        elif method == "tools/list":
            res = {"tools": [
                {"name": "gregorian_to_hijri", "description": "Convert Gregorian date to Saudi Umm al-Qura Hijri date", "inputSchema": {"type": "object", "properties": {"year": {"type": "integer"}, "month": {"type": "integer"}, "day": {"type": "integer"}}, "required": ["year", "month", "day"]}},
                {"name": "add_settlement_days", "description": "Calculate T+N MENA banking settlement date (SA/EG/AE)", "inputSchema": {"type": "object", "properties": {"iso_start": {"type": "string"}, "business_days": {"type": "integer"}, "market": {"type": "string"}}, "required": ["iso_start", "business_days"]}},
            ]}
        elif method == "tools/call":
            nm, args = params.get("name"), params.get("arguments") or {}
            out = gregorian_to_hijri(args["year"], args["month"], args["day"]) if nm == "gregorian_to_hijri" else {"settlement_date": add_settlement_days(args["iso_start"], args["business_days"], args.get("market", "SA"))}
            res = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}
        else:
            res = {}
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": rid, "result": res}, ensure_ascii=False) + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    serve_stdio()

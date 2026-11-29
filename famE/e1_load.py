import csv,datetime as dt
def d(s,f): return dt.datetime.strptime(s,f).date()
def spx():
    return {d(r['DATE'],'%m/%d/%Y'):float(r['SPX']) for r in csv.DictReader(open('/home/claude/daily_data/spx_cboe_1975_2026.csv'))}
def vix():
    return {d(r['DATE'],'%m/%d/%Y'):float(r['CLOSE']) for r in csv.DictReader(open('/home/claude/daily_data/vix_cboe_1990_2026.csv'))}
def fred():
    o={}
    for r in csv.DictReader(open('/mnt/user-data/uploads/0df43d47-VXVCLS.csv')):
        try: o[d(r['observation_date'],'%Y-%m-%d')]=float(r['VXVCLS'])
        except ValueError: pass
    return o
def cboe3():
    return {d(r['DATE'],'%m/%d/%Y'):float(r['CLOSE']) for r in csv.DictReader(open('/mnt/user-data/uploads/6b5d6c3f-VIX3M_History.csv'))}

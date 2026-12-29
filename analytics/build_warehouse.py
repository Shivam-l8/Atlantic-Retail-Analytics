"""Atlantic Retail Intelligence: deterministic fictional store/SKU/day model.
No employer, customer, or real transaction data. Python simulation + SQLite SQL transformations.
Run from any directory: python3 analytics/build_warehouse.py --output data
Optional --database builds the full daily-grain SQLite warehouse for exploration.
"""
from __future__ import annotations
from pathlib import Path
import argparse,csv,json,random,sqlite3,math,statistics
from datetime import date,timedelta
ROOT=Path(__file__).resolve().parents[1]
SEED=20261228
STORES=[
 (1,'Halifax Central','Halifax',1.28,3,0.99),
 (2,'Dartmouth Harbour','Dartmouth',1.12,3,0.97),
 (3,'Bedford Commons','Bedford',1.02,4,0.96),
 (4,'Sackville Market','Lower Sackville',.87,4,.95),
 (5,'Valley Fresh','Wolfville',.79,4,.93)]
CATEGORIES=[(1,'Produce',.33,True),(2,'Dairy',.27,True),(3,'Bakery',.44,True),(4,'Pantry',.32,False),(5,'Frozen',.29,False),(6,'Household',.39,False)]
PRODUCTS=[
 (1,1,'Bananas · 1kg',199,28),(2,1,'Apples · 1kg',499,16),(3,1,'Tomatoes · 500g',349,20),(4,1,'Salad mix',449,14),
 (5,2,'Milk · 2L',529,21),(6,2,'Yogurt · 750g',449,14),(7,2,'Cheese · 400g',699,13),(8,2,'Eggs · dozen',429,20),
 (9,3,'Whole wheat bread',329,23),(10,3,'Bagels · 6 pack',449,13),(11,3,'Muffins · 6 pack',599,11),(12,3,'Dinner rolls',399,12),
 (13,4,'Pasta · 900g',329,17),(14,4,'Rice · 2kg',749,10),(15,4,'Canned tomatoes',199,19),(16,4,'Cereal · 500g',549,11),
 (17,5,'Frozen berries · 600g',699,10),(18,5,'Frozen vegetables · 750g',399,16),(19,5,'Frozen pizza',699,10),(20,5,'Ice cream · 1.5L',649,9),
 (21,6,'Dish soap · 1L',449,9),(22,6,'Paper towels · 6 roll',999,8),(23,6,'Laundry detergent · 1.8L',1299,7),(24,6,'All-purpose cleaner',499,9)]
START=date(2025,1,1);END=date(2026,11,30)
def simulate(con):
 rng=random.Random(SEED); catmap={c[0]:c for c in CATEGORIES}
 con.executescript('''
 CREATE TABLE dim_store(store_id INTEGER PRIMARY KEY,store TEXT,market TEXT);
 CREATE TABLE dim_category(category_id INTEGER PRIMARY KEY,category TEXT,perishable INTEGER);
 CREATE TABLE dim_product(product_id INTEGER PRIMARY KEY,category_id INTEGER,product TEXT,list_price_cents INTEGER);
 CREATE TABLE fact_daily(day TEXT,week_start TEXT,store_id INTEGER,product_id INTEGER,category_id INTEGER,
   opening_units INTEGER,receipt_units INTEGER,demand_units INTEGER,units_sold INTEGER,lost_units INTEGER,
   waste_units INTEGER,closing_units INTEGER,promo INTEGER,unit_price_cents INTEGER,unit_cost_cents INTEGER,
   net_sales_cents INTEGER,cogs_cents INTEGER,discount_cents INTEGER,lost_sales_cents INTEGER,waste_cost_cents INTEGER,
   PRIMARY KEY(day,store_id,product_id));
 ''')
 con.executemany('INSERT INTO dim_store VALUES (?,?,?)',[(s[0],s[1],s[2]) for s in STORES])
 con.executemany('INSERT INTO dim_category VALUES (?,?,?)',[(c[0],c[1],int(c[3])) for c in CATEGORIES])
 con.executemany('INSERT INTO dim_product VALUES (?,?,?,?)',[(p[0],p[1],p[2],p[3]) for p in PRODUCTS])
 pending={}; inventory={}; previous_orders={}
 for sid,_,_,size,lead,service in STORES:
  for pid,cid,_,price,base in PRODUCTS:
   inventory[sid,pid]=round(base*size*(4.0 if catmap[cid][3] else 6.0))
   previous_orders[sid,pid]=-99
 data=[];days=(END-START).days+1
 for i in range(days):
  day=START+timedelta(days=i); week=day-timedelta(days=day.weekday()); dow=day.weekday()
  for sid,_,_,size,lead,service in STORES:
   for pid,cid,_,price,base in PRODUCTS:
    _,_,base_margin,perishable=catmap[cid]; key=sid,pid
    # Regional synthetic demand, promotions, seasonality and growth across matched periods.
    year_growth=1+(day.year-2025)*(.055 + .012*(sid%3))
    season=1+.12*math.sin((day.month-1)*2*math.pi/12)+(0.16 if day.month in (11,12) else 0)
    if cid==5 and day.month in (6,7,8):season+=.16
    if cid==1 and day.month in (7,8):season+=.13
    weekend=1.18 if dow in (4,5) else .91 if dow==0 else 1
    promo=((i//7+pid*3+sid)%9==0); discount=.15+(.05 if (pid+sid)%3==0 else 0)
    mean=base*size*season*weekend*year_growth*(1.40 if promo else 1)
    demand=max(0,round(rng.gauss(mean,max(1.1,mean*.19))))
    # Price inflation and variable costs. Scenario is intentionally auditable.
    full_price=round(price*(1+.03*(day.year-2025)))
    unit_price=round(full_price*(1-discount)) if promo else full_price
    cost=round(price*(1-base_margin)*(1+.045*(day.year-2025))*(1+.012*math.sin(i/45+pid)))
    opening=inventory[key]
    receipt=pending.pop((i,sid,pid),0)
    available=opening+receipt
    sold=min(demand,available); lost=demand-sold; after=available-sold
    shrink_prob=(.045 if cid in (1,3) else .018 if cid==2 else .0025)
    waste=min(after,max(0,round(after*shrink_prob*rng.uniform(.35,1.65)))) if perishable else (1 if after>22 and rng.random()<shrink_prob else 0)
    close=after-waste;inventory[key]=close
    data.append((day.isoformat(),week.isoformat(),sid,pid,cid,opening,receipt,demand,sold,lost,waste,close,int(promo),unit_price,cost,sold*unit_price,sold*cost,sold*(full_price-unit_price),lost*unit_price,waste*cost))
    # Reorder based on current stock + pipeline; independent of future realized demand.
    cadence=3 if perishable else 5
    if (i+sid+pid)%cadence==0:
     pipeline=sum(pending.get((i+j,sid,pid),0) for j in range(1,lead+3))
     typical=base*size*season*year_growth
     coverage=(lead+cadence+1.1 if perishable else lead+cadence+2.0)
     target=round(typical*coverage); needed=max(0,target-close-pipeline)
     if needed:
      # Fictional supplier disruption in fall 2026 for Valley produce & bakery.
      disruption=day.year==2026 and day.month in (9,10,11) and sid==5 and cid in (1,3)
      service_now=service-(.23 if disruption else .0)
      received=round(needed*max(.45,min(1.0,rng.gauss(service_now,.05))))
      due=i+lead+(1 if disruption and rng.random()<.6 else 0)
      pending[due,sid,pid]=pending.get((due,sid,pid),0)+received
  if len(data)>=6000:
   con.executemany('INSERT INTO fact_daily VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',data);data=[]
 if data:con.executemany('INSERT INTO fact_daily VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',data)
 con.executescript((ROOT/'analytics'/'retail_model.sql').read_text());con.commit()
 return days

def export(con,name,sql,out):
 cur=con.execute(sql); headers=[x[0] for x in cur.description]; records=cur.fetchall()
 with (out/name).open('w',newline='',encoding='utf-8') as f: csv.writer(f).writerows([headers,*records])
 return len(records)

def main(out:Path,database:Path|None=None):
 out.mkdir(parents=True,exist_ok=True)
 if database and database.exists():raise FileExistsError(f'Refusing to replace {database}')
 con=sqlite3.connect(str(database) if database else ':memory:');days=simulate(con)
 # Assertions: no double counting, all stock balances, nonnegative amounts, exact primary key.
 n=con.execute('SELECT COUNT(*) FROM fact_daily').fetchone()[0]; assert n==days*len(STORES)*len(PRODUCTS)==83880
 assert not con.execute('SELECT COUNT(*) FROM fact_daily WHERE opening_units+receipt_units-units_sold-waste_units<>closing_units OR demand_units<>units_sold+lost_units OR closing_units<0 OR units_sold<0 OR net_sales_cents<>units_sold*unit_price_cents OR cogs_cents<>units_sold*unit_cost_cents').fetchone()[0]
 assert not con.execute('''SELECT COUNT(*) FROM fact_daily a JOIN fact_daily b ON b.day=date(a.day,'+1 day') AND a.store_id=b.store_id AND a.product_id=b.product_id WHERE a.closing_units<>b.opening_units''').fetchone()[0]
 for src,v,key in [('monthly_sales','net_sales_cents','sales_cents'),('monthly_inventory','lost_units','lost_units')]:
  a=con.execute(f"SELECT SUM({v}) FROM fact_daily WHERE substr(day,6,2)<='11'").fetchone()[0]
  b=con.execute(f'SELECT SUM({key}) FROM {src}').fetchone()[0];assert a==b
 assert not con.execute("SELECT COUNT(*) FROM monthly_sales WHERE substr(month_key,1,4)='2026' AND target_sales_cents IS NULL").fetchone()[0]
 counts={}
 for name,sql in [('stores.csv','SELECT * FROM dim_store ORDER BY store_id'),('categories.csv','SELECT * FROM dim_category ORDER BY category_id'),('products.csv','SELECT * FROM dim_product ORDER BY product_id'),('monthly_sales.csv','SELECT * FROM monthly_sales ORDER BY month_key,store_id,product_id'),('monthly_inventory.csv','SELECT * FROM monthly_inventory ORDER BY month_key,store_id,product_id'),('forecast_holdout.csv','SELECT * FROM forecast_holdout ORDER BY week_start,store_id,category_id'),('store_scorecard.csv','SELECT * FROM store_scorecard ORDER BY sales_rank')]:
  counts[name]=export(con,name,sql,out)
 # Aggregate 2026 Jan-Nov vs Jan-Nov 2025; percent metrics calculated from additive totals.
 def scalar(sql):return con.execute(sql).fetchone()[0]
 s=con.execute("""SELECT SUM(sales_cents),SUM(cogs_cents),SUM(target_sales_cents),SUM(discount_cents),SUM(promo_sales_cents) FROM monthly_sales WHERE substr(month_key,1,4)='2026'""").fetchone()
 prev=scalar("SELECT SUM(sales_cents) FROM monthly_sales WHERE substr(month_key,1,4)='2025'")
 inv=con.execute("""SELECT SUM(observed_sku_days),SUM(stockout_sku_days),SUM(demand_units),SUM(lost_units),SUM(lost_sales_cents),SUM(waste_cost_cents) FROM monthly_inventory WHERE substr(month_key,1,4)='2026'""").fetchone()
 fc=con.execute('SELECT SUM(actual_units),SUM(rolling_abs_error),SUM(seasonal_abs_error),SUM(rolling_bias_units),SUM(seasonal_bias_units) FROM forecast_holdout').fetchone()
 worst=con.execute("""SELECT s.store,c.category,SUM(i.lost_units),SUM(i.demand_units),SUM(i.lost_sales_cents)
 FROM monthly_inventory i JOIN dim_store s USING(store_id) JOIN dim_category c USING(category_id)
 WHERE i.month_key LIKE '2026-%' GROUP BY 1,2 ORDER BY 5 DESC LIMIT 1""").fetchone()
 top=con.execute("""SELECT s.store, sc.current_sales, sc.yoy_pct FROM store_scorecard sc JOIN dim_store s USING(store_id) ORDER BY sc.sales_rank LIMIT 1""").fetchone()
 summary={'seed':SEED,'fictional_only':True,'daily_rows':n,'days':days,'stores':len(STORES),'products':len(PRODUCTS),'categories':len(CATEGORIES),'reporting_period':'Jan–Nov 2026 vs Jan–Nov 2025','sales_cents':s[0],'gross_profit_cents':s[0]-s[1],'gross_margin':(s[0]-s[1])/s[0],'prior_sales_cents':prev,'yoy_growth':(s[0]-prev)/prev,'target_sales_cents':s[2],'target_attainment':s[0]/s[2],'promotion_share':s[4]/s[0],'stockout_rate':inv[1]/inv[0],'fill_rate':1-inv[3]/inv[2],'lost_units':inv[3],'lost_sales_cents':inv[4],'waste_cost_cents':inv[5],'forecast_actual_units':fc[0],'rolling_wmape':fc[1]/fc[0],'seasonal_wmape':fc[2]/fc[0],'rolling_bias':fc[3]/fc[0],'seasonal_bias':fc[4]/fc[0],'worst_store_category':list(worst),'top_store':list(top),'export_rows':counts}
 assert counts['forecast_holdout.csv']==12*5*6
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary,indent=2));con.close();return summary
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'data');parser.add_argument('--database',type=Path)
 a=parser.parse_args();main(a.output,a.database)

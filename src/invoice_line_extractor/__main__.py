import argparse, csv, io, re
from pathlib import Path

LINE=re.compile(r"^\s*(?P<name>[^|]+?)\s*\|\s*(?P<qty>\d+(?:\.\d+)?)\s*\|\s*[$€£]?\s*(?P<price>\d+(?:\.\d{1,2})?)\s*$")
TOTAL=re.compile(r"^\s*(?:total|amount due)\s*[:|]\s*[$€£]?\s*(\d+(?:\.\d{1,2})?)",re.I)
def extract(text):
 items=[]; stated=None
 for no,line in enumerate(text.splitlines(),1):
  m=LINE.match(line)
  if m:
   qty=float(m.group("qty")); price=float(m.group("price")); items.append({"line":no,"description":m.group("name").strip(),"quantity":qty,"unit_price":price,"amount":round(qty*price,2)})
  t=TOTAL.match(line)
  if t: stated=float(t.group(1))
 calculated=round(sum(x["amount"] for x in items),2); return {"items":items,"calculated":calculated,"stated":stated,"difference":round((stated-calculated),2) if stated is not None else None}
def markdown(x):
 out=["# Invoice Review","","| Description | Qty | Unit price | Amount | Source |","|---|---:|---:|---:|---:|"]+[f"| {i['description']} | {i['quantity']:g} | {i['unit_price']:.2f} | {i['amount']:.2f} | line {i['line']} |" for i in x["items"]]+["",f"Calculated subtotal: **{x['calculated']:.2f}**",f"Stated total: **{x['stated'] if x['stated'] is not None else 'not found'}**",f"Difference: **{x['difference'] if x['difference'] is not None else 'n/a'}**"]
 return "\n".join(out)+"\n"
def main(argv=None):
 p=argparse.ArgumentParser(description="Extract reviewable invoice lines from copied text"); p.add_argument("invoice"); p.add_argument("--output","-o"); p.add_argument("--csv")
 a=p.parse_args(argv); result=extract(Path(a.invoice).read_text()); text=markdown(result); Path(a.output).write_text(text) if a.output else print(text)
 if a.csv:
  with Path(a.csv).open("w",newline="") as f:
   w=csv.DictWriter(f,fieldnames=("description","quantity","unit_price","amount")); w.writeheader(); w.writerows({k:v for k,v in x.items() if k!="line"} for x in result["items"])
if __name__=="__main__": main()

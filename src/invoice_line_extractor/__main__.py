import argparse, csv, io, re
from pathlib import Path

def extract(text, locale="dot"):
 if locale not in ("dot", "comma"):
  raise ValueError("locale must be 'dot' or 'comma'")
 sep = "," if locale == "comma" else r"\."
 price_pattern = rf"\d+(?:{sep}\d{{1,2}})?"
 item = re.compile(rf"^\s*(?P<name>[^|]+?)\s*\|\s*(?P<qty>\d+(?:{sep}\d+)?)\s*\|\s*[$€£]?\s*(?P<price>{price_pattern})\s*$")
 # A separator from the other locale must not leave a partial integer total.
 total = re.compile(rf"^\s*(?:total|amount due)\s*[:|]\s*[$€£]?\s*({price_pattern})(?![\d.,])", re.I)
 def number(value):
  return float(value.replace(",", "."))
 items=[]; stated=None
 for no,line in enumerate(text.splitlines(),1):
  m=item.match(line)
  if m:
   qty=number(m.group("qty")); price=number(m.group("price")); items.append({"line":no,"description":m.group("name").strip(),"quantity":qty,"unit_price":price,"amount":round(qty*price,2)})
  t=total.match(line)
  if t: stated=number(t.group(1))
 calculated=round(sum(x["amount"] for x in items),2); return {"items":items,"calculated":calculated,"stated":stated,"difference":round((stated-calculated),2) if stated is not None else None}
def markdown(x):
 out=["# Invoice Review","","| Description | Qty | Unit price | Amount | Source |","|---|---:|---:|---:|---:|"]+[f"| {i['description']} | {i['quantity']:g} | {i['unit_price']:.2f} | {i['amount']:.2f} | line {i['line']} |" for i in x["items"]]+["",f"Calculated subtotal: **{x['calculated']:.2f}**",f"Stated total: **{x['stated'] if x['stated'] is not None else 'not found'}**",f"Difference: **{x['difference'] if x['difference'] is not None else 'n/a'}**"]
 return "\n".join(out)+"\n"
def main(argv=None):
 p=argparse.ArgumentParser(description="Extract reviewable invoice lines from copied text"); p.add_argument("invoice"); p.add_argument("--output","-o"); p.add_argument("--csv")
 p.add_argument("--locale", choices=("dot", "comma"), default="dot", help="Input decimal separator (default: dot)")
 a=p.parse_args(argv); result=extract(Path(a.invoice).read_text(), locale=a.locale); text=markdown(result); Path(a.output).write_text(text) if a.output else print(text)
 if a.csv:
  with Path(a.csv).open("w",newline="") as f:
   w=csv.DictWriter(f,fieldnames=("description","quantity","unit_price","amount")); w.writeheader(); w.writerows({k:v for k,v in x.items() if k!="line"} for x in result["items"])
if __name__=="__main__": main()

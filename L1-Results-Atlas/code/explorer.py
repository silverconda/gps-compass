from pathlib import Path
import json,pandas as pd
R=Path(__file__).resolve().parents[1];d=pd.read_csv(R/'data/heading-cases.csv')
plates=json.loads((R/'data/plates.json').read_text())
template=(R/'code/explorer-template.html').read_text()
(R/'Explore.html').write_text(template.replace('/*CASES*/',d.to_json(orient='records',double_precision=7)).replace('/*PLATES*/',json.dumps(plates)),encoding='utf-8')

"""Datos sintéticos de expedientes históricos; objetivo: resolución fuera de plazo."""
import csv, random, json, joblib, sklearn
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
ROOT=Path(__file__).resolve().parents[1]; DATASET=ROOT/'data'/'datos_sinteticos.csv'; MODEL_PATH=ROOT/'models'/'random_forest.joblib'; METRICS_PATH=ROOT/'models'/'metricas.json'
FEATURES=['Tipo de trámite','Días esperando','Otros pendientes del área','Días restantes','Documento pendiente','Observaciones previas']
PLAZOS=[15,7,20,10,10]
def train_and_save():
 r=random.Random(528); X=[]; y=[]; historical=[]
 for _ in range(2400):
  t=r.randrange(5); limit=PLAZOS[t]; elapsed=r.randrange(limit); left=limit-elapsed; load=r.randrange(26); missing=r.randrange(2); obs=r.randrange(4)
  # Simulate actual remaining processing time, not a label copied from a priority score.
  remaining=max(1,round([4,2,6,3,3][t]+.28*load+3*missing+1.8*obs+r.gauss(0,2.8)))
  late=int(remaining>left); x=[t,elapsed,load,left,missing,obs]; X.append(x);y.append(late);historical.append(x+[elapsed+remaining,late])
 a,b,c,d=train_test_split(X,y,test_size=.25,random_state=528,stratify=y)
 m=RandomForestClassifier(n_estimators=140,max_depth=9,random_state=528,class_weight='balanced');m.fit(a,c);p=m.predict(b)
 metrics=dict(total=len(X),train=len(a),test=len(b),accuracy=accuracy_score(d,p),precision=precision_score(d,p,zero_division=0),recall=recall_score(d,p,zero_division=0),f1=f1_score(d,p,zero_division=0),matrix=confusion_matrix(d,p).tolist(),importance=m.feature_importances_.tolist(),features=FEATURES,algorithm='Random Forest',trees=140,threshold=.5,sklearn_version=sklearn.__version__,data_source='Datos sintéticos; plazos ilustrativos, no oficiales',target='Resolución fuera del plazo')
 DATASET.parent.mkdir(exist_ok=True);MODEL_PATH.parent.mkdir(exist_ok=True)
 with DATASET.open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['tipo','dias_espera','carga','plazo_restante','documento_pendiente','observaciones','dias_totales_resolucion','fuera_de_plazo']);w.writerows(historical)
 joblib.dump(m,MODEL_PATH);METRICS_PATH.write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8');return m,metrics
if __name__=='__main__': print(json.dumps(train_and_save()[1],ensure_ascii=False,indent=2))

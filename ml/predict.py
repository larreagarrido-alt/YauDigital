import json,joblib,sklearn
from .train import MODEL_PATH,METRICS_PATH,train_and_save
if MODEL_PATH.exists() and METRICS_PATH.exists() and json.loads(METRICS_PATH.read_text(encoding='utf-8')).get('sklearn_version')==sklearn.__version__: MODEL=joblib.load(MODEL_PATH);METRICS=json.loads(METRICS_PATH.read_text(encoding='utf-8'))
else: MODEL,METRICS=train_and_save()
def predict(t,days,load,deadline,incomplete,observations):
 return round(float(MODEL.predict_proba([[t,min(days,30),min(load,25),max(1,deadline),incomplete,min(observations,3)]])[0][1]),4)

import os,sys,tempfile,unittest,pickle,hashlib,csv
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
TMP=tempfile.TemporaryDirectory()
os.environ["APP_DATA_DIR"]=TMP.name
from app import app,db
from model_service import MODELS, predict
from schemas import SCHEMAS
from werkzeug.security import generate_password_hash
app.testing=True
SAMPLES={
 "heart":[63,1,3,145,233,1,0,150,0,2.3,0,0,1],
 "liver":[65,.7,.1,187,16,18,6.8,3.3,.9,0],
 "diabetes":[2,120,70,25,80,28,.4,45]}
HASHES={"heart":"29f6cf5d0742c49f30dfcfc0749ec8bc9e9ee917d31d1ebcfe2535fa2c1c0e17","liver":"747bc24269bf3ee180261d970c73abcc308f01942307f99e189f1b16d30765da","diabetes":"6687a555f278367a2116de1ec16962ce03be79d755af73068f2bc1d964bb43b5","kidney":"4c9821f922cbf2314fd20565ffa0da7a238aad2caa513d1c11494c080ab1266b","cancer":"c27410a49b274cc4c33d04433112fb636a296dc7721061e8d015c39d27651993"}
class Holder:
    def __setstate__(self,state):self.__dict__.update(state)
class RawTree:
    def __init__(self,*args):pass
    def __setstate__(self,state):self.state=state
class RawReader(pickle.Unpickler):
    def find_class(self,module,name):
        if module=="sklearn.tree._tree" and name=="Tree":return RawTree
        if name in ("RandomForestClassifier","DecisionTreeClassifier"):return Holder
        return super().find_class(module,name)
def raw_proba(model,rows):
    rows=np.asarray(rows,dtype=np.float32); probs=[]
    for est in model.estimators_:
        state=est.tree_.state; n=state["nodes"]; vals=state["values"]; out=[]
        for row in rows:
            idx=0
            while n[idx]["left_child"]!=-1:
                idx=n[idx]["left_child"] if row[n[idx]["feature"]] <= n[idx]["threshold"] else n[idx]["right_child"]
            v=vals[idx,0];out.append(v/v.sum())
        probs.append(out)
    return np.mean(probs,axis=0)
class Client:
    def __init__(self):
        self.c=app.test_client();self.csrf=self.c.get("/api/session").json["csrf"]
    def request(self,method,path,data=None):
        r=self.c.open("/api"+path,method=method,json=data,headers={"X-CSRF-Token":self.csrf})
        if r.is_json and isinstance(r.json,dict) and r.json.get("csrf"):self.csrf=r.json["csrf"]
        return r
    def register(self,email):return self.request("POST","/auth/register",{"email":email,"name":"Sample user","password":"TestPassword123!"})
class TestSystem(unittest.TestCase):
    def test_frozen_model_integrity_and_equivalence(self):
        rng=np.random.default_rng(9)
        for name,model in MODELS.items():
            path=ROOT/"models"/(name+".pkl")
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),HASHES[name])
            with path.open("rb") as f:raw=RawReader(f).load()
            values=rng.uniform(0,100,(100,model.n_features_in_))
            if name in SAMPLES:values=np.vstack([values,SAMPLES[name]])
            if name=="heart":
                with (ROOT/"Dataset/heart.csv").open(encoding="utf-8-sig") as f:
                    values=np.vstack([values,[[float(r[k["key"]]) for k in SCHEMAS[name]["fields"]] for r in csv.DictReader(f)]])
            if name=="liver":
                with (ROOT/"Dataset/indian_liver_patient.csv").open() as f:
                    values=np.vstack([values,[[int(r["Gender"]=="Male") if k["key"]=="Gender_Male" else float(r[k["key"]] or .9470639032815201) for k in SCHEMAS[name]["fields"]] for r in csv.DictReader(f)]])
            expected=raw_proba(raw,values)
            np.testing.assert_allclose(model.predict_proba(values),expected,atol=1e-12)
            np.testing.assert_array_equal(model.predict(values),raw.classes_[np.argmax(expected,axis=1)])
        self.assertEqual(set(MODELS),set(HASHES))
    def test_workflows(self):
        c=Client()
        self.assertEqual(c.request("GET","/predictions").status_code,401)
        self.assertEqual(c.register("one@example.test").status_code,200)
        self.assertEqual(c.request("GET","/admin/dashboard").status_code,403)
        self.assertEqual(c.c.post("/api/feedback",json={"rating":5}).status_code,403)
        ids=[]
        for disease,values in SAMPLES.items():
            inp=dict(zip([x["key"] for x in SCHEMAS[disease]["fields"]],values))
            r=c.request("POST","/predict/"+disease,{"inputs":inp})
            self.assertEqual(r.status_code,201,r.json)
            self.assertEqual(r.json["class"],predict(disease,values))
            self.assertEqual(r.json["association"],r.json["class"]==SCHEMAS[disease]["positive"])
            ids.append(r.json["id"])
            self.assertEqual(c.request("GET",f"/predictions/{ids[-1]}/report").data[:4],b"%PDF")
            inp.pop(next(iter(inp)));self.assertEqual(c.request("POST","/predict/"+disease,{"inputs":inp}).status_code,400)
        self.assertEqual(len(c.request("GET","/predictions").json),3)
        self.assertEqual(c.request("GET","/hospitals").json,[])
        self.assertEqual(c.request("POST","/feedback",{"rating":5,"category":"Experience","comment":"App works"}).status_code,201)
        self.assertIn("reply",c.request("POST","/chat",{"message":"explain results"}).json)
        other=Client();other.register("two@example.test")
        self.assertEqual(other.request("GET",f"/predictions/{ids[0]}").status_code,404)
        self.assertEqual(other.request("DELETE",f"/predictions/{ids[0]}").status_code,404)
        self.assertEqual(other.request("GET",f"/predictions/{ids[0]}/report").status_code,404)
        with app.app_context():
            db().execute("INSERT INTO users(name,email,password,role,created_at) VALUES(?,?,?,?,?)",("Admin","admin@example.test",generate_password_hash("AdminPassword123!"),"admin","2026-12-20"));db().commit()
        a=Client();self.assertEqual(a.request("POST","/auth/login",{"email":"admin@example.test","password":"AdminPassword123!","admin":True}).status_code,200)
        self.assertEqual(a.request("GET","/admin/dashboard").json["predictions"],3)
        # Fictional test fixture only in temp database, never shipped or presented to users.
        fixture={"name":"TEST ONLY","address":"test address","location":"test location","phone":"0000000000","specialties":"test specialty","source":"https://example.test"}
        self.assertEqual(a.request("POST","/admin/hospitals",fixture).status_code,201)
        hid=c.request("GET","/hospitals").json[0]["id"]
        self.assertEqual(a.request("PUT",f"/admin/hospitals/{hid}",{**fixture,"name":"TEST UPDATED"}).status_code,200)
        self.assertEqual(a.request("DELETE",f"/admin/hospitals/{hid}").status_code,200)
        f=a.request("GET","/admin/feedback").json[0]
        self.assertEqual(a.request("PATCH",f"/admin/feedback/{f['id']}",{"status":"Reviewed"}).status_code,200)
        u=[u for u in a.request("GET","/admin/users").json if u["email"]=="two@example.test"][0]
        self.assertEqual(a.request("PATCH",f"/admin/users/{u['id']}",{"active":False}).status_code,200)
        self.assertEqual(other.request("GET","/predictions").status_code,401)
        self.assertEqual(c.request("PATCH","/profile",{"name":"Updated Name"}).json["user"]["name"],"Updated Name")
        self.assertEqual(c.request("POST","/profile/password",{"current_password":"TestPassword123!","password":"NewPassword123!"}).status_code,200)
        self.assertEqual(c.request("DELETE",f"/predictions/{ids[0]}").status_code,200)
        self.assertEqual(c.request("POST","/auth/logout").status_code,200)
        self.assertEqual(c.request("GET","/predictions").status_code,401)
        self.assertEqual(c.request("POST","/auth/login",{"email":"one@example.test","password":"NewPassword123!"}).status_code,200)
if __name__=="__main__":unittest.main(verbosity=2)

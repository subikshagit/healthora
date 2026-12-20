"""Exact feature order and numeric types retained from the supplied Flask app."""
import math
def f(key,label,group,kind="int",min=0,max=100000,options=None,hint=""):
    return dict(key=key,label=label,group=group,kind=kind,min=min,max=max,options=options,hint=hint)
def codes(key,label,group,vals,hint="Use the numeric code from the supplied dataset."):
    return f(key,label,group,options=[{"value":v if isinstance(v,int) else v[0],"label":str(v) if isinstance(v,int) else v[1]} for v in vals],hint=hint)
sex=[(0,"Female (0)"),(1,"Male (1)")]
yn=[(0,"No (0)"),(1,"Yes (1)")]
SCHEMAS={
 "heart":dict(title="Heart disease",subtitle="Cardiovascular assessment",positive=1,fields=[
 f("age","Age (years)","Personal information",min=1,max=120),codes("sex","Recorded sex","Personal information",sex),
 codes("cp","Chest pain type code","Cardiovascular measurements",range(4)),
 f("trestbps","Resting blood pressure (mmHg)","Cardiovascular measurements",min=1,max=400),
 f("chol","Serum cholesterol (mg/dL)","Cardiovascular measurements",min=1,max=2000),
 codes("fbs","Fasting blood sugar > 120 mg/dL","Cardiovascular measurements",yn),
 codes("restecg","Resting ECG result code","Cardiac test results",range(3)),
 f("thalach","Maximum heart rate (bpm)","Cardiac test results",min=1,max=350),
 codes("exang","Exercise-induced angina","Cardiac test results",yn),
 f("oldpeak","Exercise ST depression","Cardiac test results","float",0,30),
 codes("slope","Peak exercise ST slope code","Cardiac test results",range(3)),
 codes("ca","Major vessels code","Cardiac test results",range(5)),
 codes("thal","Thal test code","Cardiac test results",range(4), "Use the dataset code (0–3), not the older 3/6/7 coding.")]),
 "liver":dict(title="Liver disease",subtitle="Liver-related laboratory assessment",positive=0,fields=[
 f("Age","Age (years)","Patient information",min=1,max=120),
 f("Total_Bilirubin","Total bilirubin (mg/dL)","Bilirubin","float",0,200),
 f("Direct_Bilirubin","Direct bilirubin (mg/dL)","Bilirubin","float",0,200),
 f("Alkaline_Phosphotase","Alkaline phosphatase (U/L)","Enzymes",max=100000),
 f("Alamine_Aminotransferase","Alanine aminotransferase (U/L)","Enzymes",max=100000),
 f("Aspartate_Aminotransferase","Aspartate aminotransferase (U/L)","Enzymes",max=100000),
 f("Total_Protiens","Total proteins (g/dL)","Protein measures","float",0,30),
 f("Albumin","Albumin (g/dL)","Protein measures","float",0,30),
 f("Albumin_and_Globulin_Ratio","Albumin/globulin ratio","Protein measures","float",0,20),
 codes("Gender_Male","Recorded sex","Patient information",sex)]),
 "diabetes":dict(title="Diabetes",subtitle="Metabolic assessment",positive=1,fields=[
 f("pregnancies","Number of pregnancies","Personal information",max=40),
 f("glucose","Glucose (mg/dL)","Clinical measurements",min=1,max=2000),
 f("bloodpressure","Diastolic blood pressure (mmHg)","Clinical measurements",min=1,max=300),
 f("skinthickness","Skin thickness (mm)","Clinical measurements",min=1,max=200),
 f("insulin","Insulin (µU/mL)","Clinical measurements",min=1,max=10000),
 f("bmi","Body mass index (kg/m²)","Clinical measurements","float",1,150),
 f("dpf","Diabetes pedigree function","Personal information","float",0,20,hint="Enter the original dataset-compatible DPF value; do not substitute family history."),
 f("age","Age (years)","Personal information",min=1,max=120)])}
def validate(disease, inputs):
    fields=SCHEMAS[disease]["fields"]
    if not isinstance(inputs,dict) or set(inputs)!= {x["key"] for x in fields}:
        raise ValueError("Submit exactly the required assessment fields.")
    clean={}
    for field in fields:
        raw=inputs[field["key"]]
        try:
            if isinstance(raw,bool): raise ValueError()
            value=float(raw)
            if not math.isfinite(value) or (field["kind"]=="int" and not value.is_integer()): raise ValueError()
        except (ValueError,TypeError): raise ValueError(field["label"]+" must be a valid number.")
        if field["options"] is not None:
            if value not in [o["value"] for o in field["options"]]: raise ValueError(field["label"]+" has an unsupported code.")
        elif not field["min"]<=value<=field["max"]: raise ValueError(field["label"]+" is outside the supported input range.")
        clean[field["key"]]=int(value) if field["kind"]=="int" else value
    return clean

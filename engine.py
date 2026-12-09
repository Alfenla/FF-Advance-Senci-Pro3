BASELINE={"general":180,"red_dot":175,"2x":170,"4x":160,"sniper":95,"free_look":135}
WEIGHTS={"general":1.0,"red_dot":.95,"2x":.82,"4x":.68,"sniper":.32,"free_look":.72}
def _number(data,key,default,low,high):
    try: value=float(data.get(key,default))
    except (TypeError,ValueError): raise ValueError(f"{key} must be numeric")
    if not low<=value<=high: raise ValueError(f"{key} must be between {low} and {high}")
    return value
def generate_sensitivity(data):
    if not isinstance(data,dict): raise ValueError("request body must be an object")
    d=data.get("device") or {}
    if not isinstance(d,dict): raise ValueError("device must be an object")
    style=data.get("play_style","balanced"); control=data.get("control","two_finger"); perf=d.get("performance","mid")
    if style not in ("rush","balanced","precision"): raise ValueError("invalid play_style")
    if control not in ("two_finger","three_finger","four_finger"): raise ValueError("invalid control")
    if perf not in ("entry","mid","high"): raise ValueError("invalid performance")
    ram=_number(d,"ram_gb",6,2,24); dpi=_number(d,"dpi",420,160,1000)
    screen=_number(d,"screen_inches",6.5,4,8.5); touch=_number(d,"touch_hz",120,60,480); fps=_number(d,"target_fps",60,30,240)
    f={"ram":max(-3,min(3,(ram-6)*.45)),"dpi":max(-4,min(4,(dpi-420)/100)),"screen":max(-2,min(2,(screen-6.5)*1.3)),"touch":max(-2,min(2,(touch-120)/120)),"fps":max(-2,min(2,(fps-60)/60)),"performance":{"entry":-2,"mid":0,"high":1.5}[perf],"style":{"rush":5,"balanced":0,"precision":-5}[style],"control":{"two_finger":0,"three_finger":1.5,"four_finger":2.5}[control]}
    total=f["ram"]*.25+f["dpi"]*.4+f["screen"]*.2+f["touch"]*.55+f["fps"]*.35+f["performance"]*.4+f["style"]+f["control"]
    s={k:int(round(max(0,min(200,v+total*WEIGHTS[k])))) for k,v in BASELINE.items()}
    return {"settings":s,"inputs":{"model":str(d.get("model","Unknown"))[:80],"ram_gb":ram,"dpi":dpi,"screen_inches":screen,"touch_hz":touch,"target_fps":fps,"performance":perf,"play_style":style,"control":control},"factor_summary":f,"method":"explainable_device_playstyle_model_v2","notice":"Calculated starting point only; not measured from Free Fire and no headshot guarantee."}
def calibrate_sensitivity(data):
    if not isinstance(data,dict) or not isinstance(data.get("settings"),dict): raise ValueError("settings object is required")
    o=_number(data,"overshoot",5,0,100); u=_number(data,"undershoot",5,0,100); t=_number(data,"tracking_score",50,0,100); st=_number(data,"stability_score",50,0,100)
    delta=max(-5,min(5,int(round((u-o)*.07+(t-50)*.025+(st-50)*.015))))
    s={}
    for k,b in BASELINE.items():
        v=_number(data["settings"],k,b,0,200); w=.35 if k=="sniper" else (.7 if k in ("2x","4x") else 1)
        s[k]=int(max(0,min(200,round(v+delta*w))))
    return {"settings":s,"calibration":{"overshoot":o,"undershoot":u,"tracking_score":t,"stability_score":st,"applied_delta":delta},"method":"multi_metric_user_feedback_calibration_v2","notice":"Small bounded adjustment from practice feedback. Re-test before adopting."}

import functools
#!/usr/bin/env python3
import os, json, time
STAMP = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def scan(root):
    c = {"py":0,"js":0,"json":0}
    for r,_,f in os.walk(root):
        for x in f:
            if x.endswith(".py"): c["py"]+=1
            elif x.endswith(".js"): c["js"]+=1
            elif x.endswith(".json"): c["json"]+=1
    return c
root="/Volumes/ssd4tb/PTN_CORE"
s=scan(root)
tot=sum(s.values()) or 1
rat={k:round(v/tot,2) for k,v in s.items()}
harmony=round(1-abs(rat["py"]-rat["js"]),2)
out={
  "meta":{"code_name":"PHI_PTN_CORE_GENESIS_SYNTH_V1","stamp_utc":STAMP},
  "scan":s,"core_alignment":{"maat_balance":harmony},
  "status":"OK","message":"Hybrid PTN Core synthesis complete."
}
print(json.dumps(out,indent=2))

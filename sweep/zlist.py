# the zipped replays in a fixed order: new batches go on the end, so numbers already given to a replay never change
import json,os
def ZL():
    o=[]
    for f in ("zips2.json","zips3.json"):
        if os.path.exists(f): o+=sorted(json.load(open(f)))
    return o

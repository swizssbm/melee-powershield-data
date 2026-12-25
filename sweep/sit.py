import json,pandas as pd,glob
C="file i n char kind press v s0 s anim fr face gv hp sx sy psx psy dashn before age dx h vx vy st type j cdx cdy cvx cvy cst lx ly lvx lvy lst oy os of dist y stage ck lag".split()
SL=['mario','fox','captain_falcon','donkey_kong','kirby','bowser','link','sheik','ness','peach','ice_climbers','nana','pikachu','samus','yoshi','jigglypuff','mewtwo','luigi','marth','zelda','young_link','dr_mario','falco','pichu','mr_game_and_watch','ganondorf','roy']
def load():
    R=[];bad=[]
    for f in sorted(glob.glob("sit_*.json")):
        for r in json.load(open(f))[0]:
            if len(r)<10: bad.append(r[0])
            else: R.append([f.split("_")[1]]+r)
    d=pd.DataFrame(R,columns=["src"]+C); d["who"]=d.char.map(lambda k:SL[k]); d["dir"]=d.vx.map(lambda v:1 if v>0 else -1 if v<0 else 0); d["toward"]=-d.face*d.dir  # 1 = facing the projectile
    return d,bad
if __name__=="__main__":
    d,bad=load(); print(len(d),pd.Series(bad).value_counts().to_dict()); print(d.groupby(["src","kind"]).size().unstack(0).fillna(0).astype(int).sort_values("own",ascending=False).to_string())
    L=d[d.kind==55]; print(L.groupby(["src","who"]).size().unstack(0).fillna(0).astype(int).to_string()); print(L.press.value_counts().to_dict()); print(L.type.value_counts().to_dict())
    print("hp",L.hp.describe(percentiles=[.02,.05,.1,.25,.5]).round(1).to_dict()); print("adt v",L[L.press=="adt"].v.describe(percentiles=[.05,.25,.5,.75,.95]).round(1).to_dict())
    print("s0",L.s0.value_counts().head(20).to_dict()); print("anim",L.anim.value_counts().head(30).to_dict()); print("toward",L.toward.value_counts().to_dict()); print("dist",(L.dx+5*(L.age)).describe().round(1).to_dict())

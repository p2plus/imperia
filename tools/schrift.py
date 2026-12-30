"""Erzeugt ImperiaSans aus Alegreya Sans (OFL): Versalziffern statt Mediävalziffern, neuer Name.
Aufruf im Projektordner, AlegreyaSans-Medium.ttf und -Bold.ttf liegen in assets/fonts: python3 tools/schrift.py (braucht fontTools)"""
from fontTools.ttLib import TTFont
import sys
for w in ("Medium","Bold"):
    p=f"assets/fonts/AlegreyaSans-{w}.ttf"; f=TTFont(p); lk={}
    for r in f["GSUB"].table.FeatureList.FeatureRecord:
        if r.FeatureTag in("lnum",):
            for i in r.Feature.LookupListIndex:
                for st in f["GSUB"].table.LookupList.Lookup[i].SubTable:
                    st=getattr(st,"ExtSubTable",st)
                    if hasattr(st,"mapping"): lk.update({k:v for k,v in st.mapping.items() if isinstance(v,str)})
    n=0
    for t in f["cmap"].tables:
        for c,g in list(t.cmap.items()):
            if 48<=c<=57 and g in lk: t.cmap[c]=lk[g]; n+=1
    for r in f["name"].names:
        s=r.toUnicode()
        if r.nameID in(1,3,4,6,16): r.string=s.replace("Alegreya Sans","Imperia Sans").replace("AlegreyaSans","ImperiaSans")
    f.save(f"assets/fonts/ImperiaSans-{w}.ttf"); print(w,n,lk.get("zero"))

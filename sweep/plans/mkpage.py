# page.html: an empty page with the simulator and the sweep's scripts in it. usage: mkpage.py <melee-ps folder>
import sys,pathlib; B=pathlib.Path(sys.argv[1]).resolve().as_uri()+'/'
L=["simulator/js/"+x for x in "engine sim trial".split()]+["simulator/data/common"]+["simulator/js/"+x for x in "heights items mods slp likely shots replay shift drift".split()]+["sweep/"+x for x in "sweep real grid plans".split()]+["simulator/js/coverage"]
open("page.html","w").write('<!doctype html><meta charset="utf-8"><body><input type="file" id="files" multiple>\n<script>window.BASE="'+B+'simulator/";window.ERR=[];addEventListener("error",e=>ERR.push(e.message+" "+e.filename+":"+e.lineno))</script>\n'+"\n".join(f'<script src="{B}{x}.js"></script>' for x in L)+"\n</body>")

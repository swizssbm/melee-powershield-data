import socket,base64,os,json,struct,subprocess,time,urllib.request,sys,shutil,glob
SP=os.path.dirname(os.getcwd()); HOME=os.environ.get("PS_HOME","."); PAGE=""  # run from a folder called sweep that has page.html in it. HOME = the project folder
LOW=0x4000 if "low" in sys.argv else 0
PORT=int(sys.argv[1]); PROF=SP+"\\edge_cdp%d"%PORT
def start():
    global E; shutil.rmtree(PROF,ignore_errors=True) # a leftover profile of an earlier check would keep that check's saved choices
    E=subprocess.Popen([os.environ.get("BROWSER_EXE",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=%d"%PORT,"--window-size=1250,1500","--user-data-dir="+PROF,"about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=LOW)
    for _ in range(60):
        try: T=json.load(urllib.request.urlopen("http://127.0.0.1:%d/json"%PORT)); break
        except Exception: time.sleep(.25)
    w=WS([t for t in T if t["type"]=="page"][0]["webSocketDebuggerUrl"]); w.call("Page.enable"); w.call("DOM.enable"); w.call("Page.navigate",url=PAGE); time.sleep(2); return w
def files(w,F):
    root=w.call("DOM.getDocument")["root"]["nodeId"]; n=w.call("DOM.querySelector",nodeId=root,selector="#files")["nodeId"]; w.call("DOM.setFileInputFiles",files=F,nodeId=n)
def end():
    subprocess.run(["taskkill","/PID",str(E.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.5); shutil.rmtree(PROF,ignore_errors=True)
class WS:
    def __init__(s,url):
        h,p=url[5:].split("/",1); a,b=h.split(":"); s.s=socket.create_connection((a,int(b))); s.s.settimeout(25); k=base64.b64encode(os.urandom(16)).decode(); s.s.sendall(f"GET /{p} HTTP/1.1\r\nHost: {h}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {k}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode()); b=b""
        while b"\r\n\r\n" not in b: b+=s.s.recv(1)
        s.i=0
    def rd(s,n):
        b=b""
        while len(b)<n: b+=s.s.recv(n-len(b))
        return b
    def msg(s):
        o=b""
        while 1:
            a,b=s.rd(2); n=b&127
            if n==126: n=struct.unpack(">H",s.rd(2))[0]
            elif n==127: n=struct.unpack(">Q",s.rd(8))[0]
            o+=s.rd(n)
            if a&128: return json.loads(o)
    def call(s,m,**p):
        s.i+=1; d=json.dumps(dict(id=s.i,method=m,params=p)).encode(); k=os.urandom(4); n=len(d); h=bytes([129])+(bytes([128|n]) if n<126 else bytes([254])+struct.pack(">H",n) if n<65536 else bytes([255])+struct.pack(">Q",n)); s.s.sendall(h+k+bytes(c^k[i%4] for i,c in enumerate(d)))
        while 1:
            r=s.msg()
            if r.get("id")==s.i:
                if "error" in r: raise Exception(r["error"])
                return r["result"]
    def js(s,e):
        r=s.call("Runtime.evaluate",expression=e,awaitPromise=True,returnByValue=True,userGesture=True)
        if "exceptionDetails" in r: raise Exception(r["exceptionDetails"])
        return r["result"].get("value")

import json,re,zipfile,sys,collections,os,glob,csv
O=sys.argv[2]
F={f["id"]:f for f in json.load(open(O+"/files.json",encoding="utf8"))}
def rd(way,i,n="content.md"):
    p="%s/out/%s/%s/%s"%(O,way,i,n)
    return open(p,encoding="utf8").read() if os.path.exists(p) else ""
def z(i): return zipfile.ZipFile(F[i]["path"])

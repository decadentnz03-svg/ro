import pathlib,hashlib,struct,json,sys
asset,filename=sys.argv[1:]
a=json.loads(pathlib.Path("reference-world-gallery/manifest.json").read_text())[asset]
b=pathlib.Path(filename).read_bytes()
assert len(b)==a["bytes"], (len(b),a["bytes"])
assert hashlib.sha256(b).hexdigest()==a["sha256"], "model changed since verified public download"
assert b[:4]==b"glTF" and struct.unpack_from("<I",b,8)[0]==len(b)
g=json.loads(b[20:20+struct.unpack_from("<I",b,12)[0]])
assert g["asset"]["extras"]["license"]=="CC BY 4.0" and g["asset"]["extras"]["author"]=="vinish.dev"
assert len(g.get("images",[]))==a["textures"] and len(g.get("nodes",[]))==a["nodes"]
print(g["asset"]["copyright"], "source bytes",len(b),"nodes",a["nodes"],"textures",a["textures"])

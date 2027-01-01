"""Pack the comparison page offline. Pass --test only with the older sheets as stand-ins."""
from pathlib import Path
from PIL import Image
import argparse,base64,hashlib,json

web=Path(__file__).resolve().parent
ver=web.parent
prev=ver.parent/"V51"/"Review"
new=ver/"Review"
order=[0,35,90,135,180,-135,-90,-35]
test=argparse.ArgumentParser()
test.add_argument("--test",action="store_true")
dry=test.parse_args().test
dest=web/"Check"/"sample.html" if dry else ver/"Delivery"/"基石少女-V51.1-八向试衣对照.html"
pictures={}
digests=set()
for variant,root,n in (("look",new,4),("coat",prev,6),("form",prev,4)):
    for angle in order:
        key=f"{variant}-{angle}"
        source=root/(key+".webp")
        if dry and variant=="look":
            source=prev/f"form-{angle}.webp"
        with Image.open(source) as image:
            if image.size!=(816*n,1116) or image.mode!="RGBA" or image.format!="WEBP":
                raise ValueError(f"Incorrect sheet {source}, {image.size}, {image.mode}")
            image.load()
            for i in range(n):
                box=image.getchannel('A').crop((816*i,0,816*(i+1),1116)).getbbox()
                if not box or box[3]-box[1]<900:
                    raise ValueError(f"Incomplete subject {i} in {source}")
        data=source.read_bytes()
        sha=hashlib.sha256(data).digest()
        if not dry and sha in digests:
            raise ValueError(f"Repeated sheet {source}")
        digests.add(sha)
        pictures[key]="data:image/webp;base64,"+base64.b64encode(data).decode("ascii")
text=(web/"compare.html").read_text(encoding="utf8")
assert text.count("__PLATES__")==1 and len(pictures)==24
text=text.replace("__PLATES__",json.dumps(pictures,separators=(",",":")))
if dry:
    text=text.replace("基石少女 · 八向试衣","样张测试 · 八向试衣")
    text=text.replace("</body>",(web/"test.html").read_text("utf8")+"</body>")
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(text,"utf8")
assert dest.read_text("utf8")==text
print(dest, dest.stat().st_size, "bytes; 24 angle sheets checked.")

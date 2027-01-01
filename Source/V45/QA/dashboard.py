"""Compile the self-contained audit charts. Re-run summary.py after an input change."""
from summary import *
def draw(dev=False):
    root=P/'Scratch' if dev else P
    m=json.loads((root/'summary.json').read_bytes())
    out=dict(labels=CH,clips=[])
    def short(x):
        return [x[k] for k in ('geom','visible','major','severe','solid','longest')]
    for s in (['dev']if dev else list(SPLITS)):
        d=m[s]
        out[s]=dict(n=d['raw']['n'],fps=d['raw']['fps'])
        for mode in MODES:
            out[s][mode]=[short(d[mode]['metrics'][k])for k in names]
    for id,c in m['clips'].items():
        row=dict(id=id,label=c['label'],n=c['frames'],split=c['split'],fps=c['fps'],trace=[])
        for mode in MODES:
            row[mode]=short(c[mode]['metrics']['major'])
            z=np.load(P/mode/c['split']/(id+'.npz'))
            u=z['views'][:,:,:,0]
            tr=[]
            for part in parts:
                values=[]
                for line in u[:,part]:
                    g,i=map(int,np.unravel_index(line.argmax(),line.shape))
                    v=float(line[g,i])
                    values.append([round(v,5),i,g+part.start])
                tr.append(values)
            row['trace'].append(tr)
        out['clips'].append(row)
    payload=json.dumps(out,separators=(',',':'),ensure_ascii=False)
    html=(P/'dashboard.template').read_text('utf8').replace('__PAYLOAD__',payload)
    (root/'index.html').write_text(html,'utf8')
if __name__=='__main__':draw('--dev'in sys.argv)


"""Dataset-reuse check for discussions/2026-12-11-il11-frozen-shoulder-dataset-reuse-claude.md.
Run from a directory holding the three GEO supplementary files (ftp.ncbi.nlm.nih.gov/geo/series/GSE140nnn/GSE140731/suppl/ etc.):
GSE140731_NGS.csv.gz, GSE190023_RNA-seq-rawcounts.csv.gz, GSE238053_4_genes_fpkm_expression.txt.gz.
Library size = sum of the gene counts in the file; permutation p-values (seed 1, 20000 shuffles). Pure stdlib."""
import gzip,csv,math
G={'IL11':'ENSG00000095752','IL11RA':'ENSG00000137070','IL6ST':'ENSG00000134352','TGFB1':'ENSG00000105329','COL1A1':'ENSG00000108821','ACTA2':'ENSG00000107796','MMP9':'ENSG00000100985'}
import itertools,random
def mwu(a,b):
    n,m=len(a),len(b)
    allv=a+b
    def U(x,y):
        return sum((xi>yj)+0.5*(xi==yj) for xi in x for yj in y)
    u=U(a,b); mu=n*m/2
    random.seed(1)
    cnt=0;N=20000
    for _ in range(N):
        random.shuffle(allv)
        if abs(U(allv[:n],allv[n:])-mu)>=abs(u-mu): cnt+=1
    return (cnt+1)/(N+1)
def rd(fn,d,idc,cols):
    with gzip.open(fn,'rt') as f:
        r=csv.reader(f,delimiter=d); h=next(r); rows=list(r)
    return h,rows
def cpm(h,rows,idc,cidx):
    tot=[sum(float(r[i]) for r in rows) for i in cidx]
    out={}
    for r in rows:
        gid=r[idc].split('.')[0]
        if gid in G.values(): out[gid]=[float(r[i])/t*1e6 for i,t in zip(cidx,tot)]
    return out,tot
def rep(name,out,ga,gb,la,lb):
    print(f'\n{name}  ({la} n={len(ga)} vs {lb} n={len(gb)})')
    for s,g in G.items():
        v=out.get(g)
        if not v: print(' ',s,'not in file');continue
        a=[v[i] for i in ga];b=[v[i] for i in gb]
        med=lambda x:sorted(x)[len(x)//2] if len(x)%2 else sum(sorted(x)[len(x)//2-1:len(x)//2+1])/2
        p=mwu(a,b)
        print(f'  {s:7s} median CPM {la}={med(a):8.2f} {lb}={med(b):8.2f} detected(>0.5cpm) {sum(x>0.5 for x in a)}/{len(a)} vs {sum(x>0.5 for x in b)}/{len(b)}  MWU p={p:.3g}')
h,rows=rd('GSE140731_NGS.csv.gz',',',0,0)
out,tot=cpm(h,rows,0,range(1,49)); rep('GSE140731 (22 AC vs 26 instability; first 22 cols=AC per paper n; ages 31-68 vs 18-35 -> age confounded)',out,range(0,22),range(22,48),'AC','ctl')
h,rows=rd('GSE190023_RNA-seq-rawcounts.csv.gz',',',0,0)
out,tot=cpm(h,rows,0,range(1,13)); rep('GSE190023',out,range(4,12),range(0,4),'AC(mild+severe)','ctl')
h,rows=rd('GSE238053_4_genes_fpkm_expression.txt.gz','\t',0,0)
ix=[h.index(f'count.{x}') for x in ['FS_1','FS_2','FS_3','FS_4','NC_1','NC_2','NC_3','NC_4']]
out,tot=cpm(h,rows,0,ix); rep('GSE238053 (counts)',out,range(0,4),range(4,8),'FS','NC')

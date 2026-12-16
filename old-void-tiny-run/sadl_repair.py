import copy, struct, argparse, hashlib, itertools, json, math, platform, time
from pathlib import Path
import torch
from torch import nn
import torch.nn.functional as f

SEEDS=(0,42,3072,101,223,509,719,1009,2027,4093)
EPS=1e-6
class JEPA(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder=nn.Sequential(nn.Conv2d(2,16,5,2,2),nn.GELU(),nn.Conv2d(16,24,3,2,1),nn.GELU(),
          nn.Conv2d(24,32,3,2,1),nn.GELU(),nn.Flatten(),nn.Linear(512,32))
        self.projector=nn.Sequential(nn.BatchNorm1d(32),nn.Linear(32,48),nn.GELU(),nn.Linear(48,16))
        self.predictor=nn.Sequential(nn.Linear(16,48),nn.GELU(),nn.Linear(48,16))
    def forward(self,x,y):
        h=self.encoder(torch.cat((x,y)))
        z=self.projector(h)
        c,t=z.chunk(2)
        return h,z,f.mse_loss(self.predictor(c),t)

def data(seed,n):
    g=torch.Generator().manual_seed(seed)
    p=9+torch.rand((n,2),generator=g)*14
    v=(torch.rand((n,2),generator=g)*2-1)*2
    typ=torch.randint(0,2,(n,1,1),generator=g)
    r=1.8+torch.rand((n,1,1),generator=g)*1.9
    axis=torch.arange(32.)
    def image(t):
        pt=p+v*t
        x=(axis[None,None,:]-pt[:,0,None,None]).abs()
        y=(axis[None,:,None]-pt[:,1,None,None]).abs()
        mask=torch.where(typ==0,(x*x+y*y).sqrt(),torch.maximum(x,y))<r
        return mask.float()+torch.randn((n,32,32),generator=g)*.06
    a,b,c=[image(t) for t in (0,1,2)]
    return torch.stack((a,b),1), torch.stack((b,c),1), torch.cat(((p+2*v-16)/7,v/2),1)

def demand(z):
    # VICReg-style variance + off-diagonal covariance (not the paper's VISReg).
    q=z-z.mean(0)
    cov=q.T@q/z.shape[0]
    d=cov.diag()
    off=cov-torch.diag(d)
    return (1-(d+1e-4).sqrt()).relu().mean()+off.square().sum()/z.shape[1]

def logdet(a):
    return 2*torch.linalg.cholesky(a).diagonal().log().sum()
def eye(a):
    return torch.eye(a.shape[-1],dtype=a.dtype,device=a.device)
def centered(x):
    return (x-x.mean(0))/math.sqrt(len(x))
def exc(x):
    c=centered(x)
    d=x.shape[1]
    m=min(d,len(x)-1)
    a=c.T@c
    return logdet(eye(a)+9*a/x.square().mean().clamp_min(EPS))/(m*math.log1p(9*d/m))
def supply(h,z,d):
    h,z=h.float(),z.detach().float()
    with torch.no_grad():
        qreg=(1-d.detach()/0.99).clamp(0,1)
        q=((qreg+EPS)*(exc(z).clamp_min(0)+EPS)).sqrt()
    x,y=centered(h),centered(z)
    a,b=x.T@x,y.T@y
    lh=torch.linalg.cholesky(a+1e-3*a.diag().mean().clamp_min(EPS)*eye(a))
    lz=torch.linalg.cholesky(b+1e-3*b.diag().mean().clamp_min(EPS)*eye(b))
    k=torch.linalg.solve_triangular(lh,x.T@y,upper=False)
    k=torch.linalg.solve_triangular(lz,k.T,upper=False).T
    gram=k.T@k if k.shape[1]<=k.shape[0] else k@k.T
    tr=logdet(eye(gram)+9*gram)/(min(h.shape[1],z.shape[1],len(h)-1)*math.log(10))
    e=exc(h)
    return ((q+EPS).log()-(torch.minimum(e,tr).clamp_min(0)+EPS).log()).relu().square()

@torch.no_grad()
def evaluate(model,probe,test):
    model.eval()
    px,_,ps=probe
    tx,ty,ts=test
    a,b=model.encoder(px).double(),model.encoder(tx).double()
    mean=a.mean(0)
    sd=a.std(0).clamp_min(1e-6)
    a,b=(a-mean)/sd,(b-mean)/sd
    a,b=[torch.cat((v,torch.ones_like(v[:,:1])),1) for v in (a,b)]
    w=torch.linalg.solve(a.T@a+torch.diag(torch.tensor([1.]*32+[0.],dtype=a.dtype)),a.T@ps.double())
    mse=(b@w-ts).square().mean().item()
    h=model.encoder(tx)
    cov=centered(h).T@centered(h)
    eig=torch.linalg.eigvalsh(cov).clamp_min(0)
    p=eig/eig.sum().clamp_min(EPS)
    rank=(-torch.special.xlogy(p,p).sum()).exp().item() if eig.sum()>0 else 0
    energy=cov.trace().item()/max(h.square().sum(1).mean().item(),EPS)
    pred=model(tx,ty)[-1].item()
    return dict(probe_mse=mse, rank=rank, energy=energy, latent_mse=pred)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def output(path,payload):
    with path.open('x',encoding='utf-8') as out:
        json.dump(payload,out,indent=2,allow_nan=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=('init','run','smoke'))
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    seeds=SEEDS if args.action!='smoke' else SEEDS[:1]
    if args.action in ('init','smoke'):
        args.dir.mkdir(parents=True,exist_ok=False)
        hashes={}
        for seed in seeds:
            torch.manual_seed(seed)
            model=JEPA()
            path=args.dir/('seed_%d.pt'%seed)
            torch.save(model.state_dict(),path)
            hashes[str(seed)]=digest(path)
        output(args.dir/'manifest.json',dict(hashes=hashes,parameters=sum(x.numel() for x in model.parameters()),
             torch=torch.__version__,platform=platform.platform(),pipeline_sha256=digest(Path(__file__))))
        if args.action=='init':
            print((args.dir/'manifest.json').read_text())
            return
    assert args.output is not None and not args.output.exists()
    manifest=json.loads((args.dir/'manifest.json').read_text())
    portable=manifest.get('format')=='f32le-v1'
    if not portable:
        assert manifest['pipeline_sha256']==digest(Path(__file__))
        assert manifest['torch'].split('+')[0]==torch.__version__.split('+')[0]
    smoke=args.action=='smoke' or (portable and len(manifest['hashes'])==1)
    if smoke:
        seeds=SEEDS[:1]
    rows=[]
    probe,test=data(910731,512 if not smoke else 64),data(812017,512 if not smoke else 64)
    for seed in seeds:
        path=args.dir/('seed_%d.%s'%(seed,'f32' if portable else 'pt'))
        assert digest(path)==manifest['hashes'][str(seed)]
        train=data(501003,2048 if not smoke else 128)
        indices=torch.randperm(len(train[0]),generator=torch.Generator().manual_seed(seed+50))
        model=JEPA()
        if portable:
            vals=struct.unpack('<%df'%manifest['parameters'],path.read_bytes())
            pos=0
            with torch.no_grad():
                assert [row[0] for row in manifest['layout']]==[name for name,_ in model.named_parameters()]
                for (name,t),row in zip(model.named_parameters(),manifest['layout']):
                    assert t.numel()==row[1]
                    t.copy_(torch.tensor(vals[pos:pos+t.numel()]).view_as(t))
                    pos+=t.numel()
                assert pos==len(vals)
        else:
            model.load_state_dict(torch.load(path,weights_only=True,map_location='cpu'))
        opt=torch.optim.AdamW(model.parameters(),lr=5e-4,weight_decay=.001)
        model.train()
        for batch in indices.split(32):
            x,y,_=train
            h,z,task=model(x[batch],y[batch])
            loss=task+0.03*demand(z)
            if not torch.isfinite(loss):
                raise RuntimeError('non-finite pretraining objective')
            opt.zero_grad()
            loss.backward()
            opt.step()
        checkpoint=copy.deepcopy(model.state_dict())
        optimizer=copy.deepcopy(opt.state_dict())
        train=data(601003,2048 if not smoke else 128)
        for arm in ['baseline','sadl']:
            start=time.perf_counter()
            model=JEPA()
            model.load_state_dict(checkpoint)
            opt=torch.optim.AdamW(model.parameters(),lr=5e-4,weight_decay=.001)
            opt.load_state_dict(copy.deepcopy(optimizer))
            before=evaluate(model,probe,test)
            model.train()
            log=[]
            for batch in indices.split(32):
                x,y,_=train
                h,z,task=model(x[batch],y[batch])
                d=demand(z)
                s=supply(h,z,d)
                l=task+0.03*d+(0.01*s if arm=='sadl' else 0)
                if not torch.isfinite(l):
                    raise RuntimeError('non-finite objective')
                opt.zero_grad()
                l.backward()
                if not all(t.grad is None or torch.isfinite(t.grad).all() for t in model.parameters()):
                    raise RuntimeError('non-finite gradient')
                opt.step()
                log.append(s.item())
            after=evaluate(model,probe,test)
            rows.append(dict(seed=seed,arm=arm,before=before,after=after,nonzero_supply_steps=sum(x>0 for x in log),
                mean_supply=sum(log)/len(log),steps=len(log),seconds=time.perf_counter()-start))
    diffs=[a['after']['probe_mse']-b['after']['probe_mse'] for a,b in zip(rows[::2],rows[1::2])]
    observed=sum(diffs)
    null=[sum(a*b for a,b in zip(diffs,c)) for c in itertools.product((-1,1),repeat=len(diffs))]
    pv=sum(abs(x)>=abs(observed)-1e-12 for x in null)/len(null)
    output(args.output,dict(experiment='conceptual checkpoint repair',smoke=smoke,rows=rows,mean_paired_gain=observed/len(diffs),
        paired_signflip_p=pv if not smoke else None,manifest=manifest,runner=platform.platform(),
        torch=torch.__version__))
    print('verified %d paired runs; output %s'%(len(diffs),args.output))
if __name__=='__main__':
    main()
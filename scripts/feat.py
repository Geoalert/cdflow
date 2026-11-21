import numpy as np,torch,torchvision,time
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from common import P as DATA
torch.set_num_threads(2)
m=torchvision.models.resnet18(weights='IMAGENET1K_V1').eval()
body=torch.nn.Sequential(m.conv1,m.bn1,m.relu,m.maxpool,m.layer1,m.layer2,m.layer3)
A=np.ones((17408,16384),np.uint8);H,W=A.shape
mean=np.array([0.485,0.456,0.406])*255;std=np.array([0.229,0.224,0.225])*255
T=1024;P=64;S=16
for src in ('b','aw'):
    M=np.load(DATA+f'{src}.npy',mmap_mode='r')
    # global colour normalisation to imagenet stats using image stats on valid area
    samp=M[::16,::16][A[::16,::16]>0].astype(np.float32);mu=samp.mean(0);sd=samp.std(0)
    F=np.zeros((H//S,W//S,256),np.float16);t0=time.time()
    for r in range(0,H,T):
        for c in range(0,W,T):
            r0,c0=max(r-P,0),max(c-P,0);r1,c1=min(r+T+P,H),min(c+T+P,W)
            x=(M[r0:r1,c0:c1].astype(np.float32)-mu)/sd
            x=torch.from_numpy(x).permute(2,0,1)[None]
            with torch.no_grad(): f=body(x)[0].permute(1,2,0).numpy()
            fr,fc=(r-r0)//S,(c-c0)//S;h=min(T,H-r)//S;w=min(T,W-c)//S
            F[r//S:r//S+h,c//S:c//S+w]=f[fr:fr+h,fc:fc+w]
        print(src,r,round(time.time()-t0),flush=True)
    np.save(DATA+f'F_{src}.npy',F)

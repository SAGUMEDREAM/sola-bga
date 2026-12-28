"""Edit the 2D tracks without re-analysing any footage."""
import argparse
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent/'tracks'
FIELDS={
    'lights':'tick,id,x,y,radius,red,green,blue,weight,vx,vy',
    'comets':'tick,id,x,y,sigma_major,sigma_minor,angle,heat,energy,vx,vy'
}

def read_csv(name,path):
    if path.read_text(encoding='utf-8-sig').splitlines()[0].strip()!=FIELDS[name]:
        raise ValueError('Use the column names from an exported CSV')
    data=np.loadtxt(path,delimiter=',',dtype='f',encoding='utf-8-sig',skiprows=1,ndmin=2)
    if data.shape[1]!=11 or not np.isfinite(data).all():raise ValueError('Expected 11 finite columns')
    if (data[:,:2]!=np.floor(data[:,:2])).any() or (data[:,:2]<0).any() or data[:,0].max()>4380:
        raise ValueError('Invalid time or ID')
    if (data[:,4]<=0).any() or (name=='comets' and (data[:,5]<=0).any()):
        raise ValueError('Invalid size')
    if len(np.unique(data[:,:2],axis=0))!=len(data):raise ValueError('Duplicate time and ID')
    if np.unique(data[:,0],return_counts=True)[1].max()>(300 if name=='comets' else 9000):
        raise ValueError('Too many emitters in one frame')
    return data[np.argsort(data[:,0],kind="stable")]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['export','check','import'])
    parser.add_argument('name',choices=FIELDS)
    parser.add_argument('csv',type=Path)
    args=parser.parse_args()
    n,p=args.name,args.csv
    track=ROOT/(n+'.npz')
    if args.action=='export':
        with np.load(track,allow_pickle=False) as source,p.open('x',encoding='utf8') as out:
            d=source['tracks']
            np.savetxt(out,d,delimiter=',',fmt=['%d','%d']+['%.9g']*9,header=FIELDS[n],comments='')
    else:
        d=read_csv(n,p)
        if args.action=='import':
            from datetime import datetime
            from shutil import copy2
            backup=track.with_suffix('.'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.npz.bak')
            copy2(track,backup)
            new=track.with_suffix('.new.npz')
            np.savez_compressed(new,tracks=d)
            new.replace(track)
            print('Backup',backup)
    print(n,len(d),'keys',len(np.unique(d[:,1])),'IDs')
if __name__=='__main__':main()

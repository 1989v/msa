# job lines of the solved photographs of the museum
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from nmk_more import *
Uz=5.2
def job(n,tail='1:10.6'):
    c=C[n]; w,h=Wd[n]; f=np.exp(c[6]); e=glob(c[:2]); d=np.array([np.sin(c[3])*np.cos(c[4]),np.cos(c[3])*np.cos(c[4])]); t=glob(np.array(c[:2])+d*20)
    return f"{n}={e[0]:.2f},{e[1]:.2f},{c[2]+Uz:.2f},{t[0]:.2f},{t[1]:.2f},{c[2]+Uz+20*np.sin(c[4]):.2f}:{tail}:{np.degrees(2*np.arctan(h/2/f)):.2f}",w,h
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='-s': np.save('~/.cache/msa-diorama/lane-seoul/nmk_jobs.npy',np.array([job(n)[0] for n in C if n in Wd and C[n] is not None])); print('\n'.join(job(n)[0] for n in C if n in Wd and C[n] is not None)); sys.exit()
    J=dict(s.split('=',1) for s in np.load('~/.cache/msa-diorama/lane-seoul/nmk_jobs.npy').tolist()); [print(f'{n}={J[n]}') for n in a]

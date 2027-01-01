# job of the D052 camera: argument = compass-free azimuth (deg from u axis) of the eye seen from the tower
import sys,subprocess,re,os,numpy as np
S=os.path.dirname(os.path.abspath(__file__)); o=subprocess.run([sys.executable,S+'/nt_d52.py'],capture_output=True,text=True).stdout
d,ze,t,f=[float(v) for v in re.search(r'dist ([\d.\-]+) eye z ([\d.\-]+) pitch ([\d.\-]+) f ([\d.\-]+)',o.replace('[','').replace(']','')).groups()]
a=np.radians(float(sys.argv[1])+15.3215); T=np.array([32.106,20.625]); e=T+d*np.array([np.cos(a),np.sin(a)]); r=np.radians(t); k=np.array([*( -np.cos(r)*np.array([np.cos(a),np.sin(a)])),np.sin(r)]); q=np.array([*e,ze])+k*60
print(f"d52={e[0]:.2f},{e[1]:.2f},{ze:.2f},{q[0]:.2f},{q[1]:.2f},{q[2]:.2f}:1:10.5:{np.degrees(2*np.arctan(512/f)):.2f}")

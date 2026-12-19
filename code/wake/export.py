"""Run from results after verify.py. Create a Tecplot ASCII ordered zone."""
import numpy as np
from scipy.ndimage import distance_transform_edt
from zipfile import ZipFile, ZIP_DEFLATED
x,y,s,r,u,v=np.loadtxt('30/field.csv',delimiter=',',skiprows=1).reshape(123,661,6).transpose(2,0,1)
w=np.gradient(np.where(s,np.nan,v),1/300,axis=1)-np.gradient(np.where(s,np.nan,u),1/300,axis=0)
good=np.isfinite(w)
w=w[tuple(distance_transform_edt(~good,return_distances=False,return_indices=True))]
w[s==1]=0
data=np.stack([x,y,u,v,np.hypot(u,v),w,s,good],axis=2).reshape(-1,8)
with open('wake.dat','w') as f:
    f.write('TITLE="Cylinder wake at 12 s, Re 100"\nVARIABLES="X_m" "Y_m" "U_m_s" "V_m_s" "Speed_m_s" "Vorticity_per_s" "Solid" "ValidDerivative"\n')
    f.write('ZONE T="Fine grid", I=661, J=123, DATAPACKING=POINT\n')
    np.savetxt(f,data,fmt='%.9g %.9g %.8g %.8g %.8g %.8g %d %d')
with ZipFile('wake.zip','w',compression=ZIP_DEFLATED,compresslevel=9) as z:
    z.write('wake.dat')

"""Parametric POD for the underside temperature. Predict six intermediate flows."""
from solve import solve,Tin
import numpy as np
from scipy.interpolate import PchipInterpolator
def main():
    flows=np.linspace(.30,1.20,13)
    surfaces=[]
    results=list(solve(4,180,flows,surfaces=surfaces))
    full=np.array(surfaces)
    assert full.shape==(13,180,56)
    H=full.reshape(13,-1)
    test=H[1::2]
    F=flows[::2]
    x=flows[1::2]
    train=H[::2]
    mean=train.mean(axis=0)
    u,s,V=np.linalg.svd(train-mean,full_matrices=False)
    rows=[]
    def score(model,r):
        for i,q in enumerate(x):
            diff=model[i]-test[i]
            rows.append([r,q,test[i].max(),model[i].max(),model[i].max()-test[i].max(),
                         np.max(abs(diff)),np.sqrt(np.mean(diff**2)),np.linalg.norm(diff)/np.linalg.norm(test[i]-Tin)])
    score(.5*(train[:-1]+train[1:]),0)
    score(PchipInterpolator(F,train,axis=0)(x),-1)
    for r in range(1,7):
        U=V[:r]
        coeff=(train-mean)@U.T
        I=PchipInterpolator(F,coeff,axis=0)
        model=I(x)@U+mean
        np.testing.assert_allclose(I(F),coeff,atol=1e-11)
        score(model,r)
        if r==3:
            np.savez_compressed('reduced.npz',flows=F,basis=U,coeff=coeff,mean=mean)
            np.savez_compressed('validation.npz',flows=x,model=model.reshape(6,180,56),test=full[1::2])
    np.savetxt('thermal_pod.csv',rows,delimiter=',',comments='',header='rank_0linear_minus1pchip,flow_L_min,reference_peak_C,model_peak_C,peak_error_K,max_abs_K,rmse_K,relative_rise_error')
    np.savetxt('variance.csv',np.c_[np.arange(1,8),s,s**2/(s@s)],delimiter=',',comments='',header='mode,sigma,fraction')
    for k in [0,-1,1,2,3,4,5,6]:
        R=np.array([row for row in rows if row[0]==k])
        print('rank, worst abs peak, max local error, worst RMSE',k,abs(R[:,4:7]).max(axis=0))
if __name__=='__main__':main()

"""POD, projected DMD, SPOD and sparse measurements from a simulated cylinder wake.
Run after record.cpp. All fits use [6,14) seconds. Leave [14,18) for evaluation.
"""
import numpy as np
from scipy.linalg import qr
from scipy.signal import windows,welch
from pathlib import Path
def write(name,cols,rows):
    np.savetxt(name,np.asarray(rows),delimiter=',',header=cols,comments='',fmt='%.12g')
def rel(truth,model):
    return np.linalg.norm(truth-model)/np.linalg.norm(truth)
def forecast(U,G,last,nsteps):
    z=U.T@last
    out=[]
    for i in range(nsteps):
        z=G@z
        out.append(U@z)
    return np.array(out).T
def coordinates(i):
    return .3+(i//2%101)*.01, .005+(i//202)*.01, i%2
def main():
    fs=60
    raw=np.fromfile('samples.bin',dtype=np.float64).reshape(720,41,101,2)
    assert np.all(np.isfinite(raw))
    # Sample times refer to frames before collision at every 125th lattice step.
    t=np.arange(len(raw))/fs+6
    Y=raw.reshape(len(raw),-1).T.copy()
    avg=Y[:,:480].mean(axis=1,keepdims=True)
    A=Y[:,:480]-avg
    B=Y[:,480:]-avg
    U,s,_=np.linalg.svd(A,full_matrices=False)
    energy=(s*s)/(s@s)
    assert np.allclose((s@s),np.sum(A*A))
    write('pod.csv','mode,sigma,energy_share,cumulative',np.c_[np.arange(1,len(s)+1),s,energy,energy.cumsum()])
    # The DMD fit uses a separate left basis of the earlier snapshots.
    X=A[:,:-1]; Y1=A[:,1:]
    W,sv,Vt=np.linalg.svd(X,full_matrices=False)
    rows=[]; eig=[]; store={}; sensor_rows=[]
    for r in [2,4,6,8,12,16,24]:
        R=U[:,:r]
        projection=R@(R.T@B)
        e=rel(B,projection)
        Wk=W[:,:r]
        G=((Wk.T@Y1)@Vt[:r].T)/sv[:r]
        # Independently fit the same reduced map by least squares.
        G2=np.linalg.lstsq((Wk.T@X).T,(Wk.T@Y1).T,rcond=None)[0].T
        np.testing.assert_allclose(G,G2,atol=2e-9)
        pred=forecast(Wk,G,A[:,-1],B.shape[1])
        ev=np.linalg.eigvals(G)
        for v in ev:
            eig.append([r,v.real,v.imag,abs(v),np.angle(v)*fs/(2*np.pi),np.log(abs(v))*fs])
        # Choose single component samples by column pivoting using only training modes.
        piv=qr(R.T,mode='economic',pivoting=True)[2][:r]
        H=R[piv]
        sparse=R@np.linalg.solve(H,B[piv])
        for j,i in enumerate(piv):sensor_rows.append([r,j+1,*coordinates(i),i])
        rows.append([r,energy[:r].sum(),e,rel(B,sparse),np.linalg.cond(H),rel(B,pred),rel(B[:,:60],pred[:,:60]),rel(B[:,-60:],pred[:,-60:]),max(abs(ev))])
        assert rel(B,sparse)>=e-1e-9 and np.allclose(B[piv],sparse[piv])
        if r==8:
            store.update(W=Wk,G=G,last=A[:,-1],mean=avg,r=R,piv=piv)
            model=pred; sensors=sparse
            print('rank 8 eigenvalues',np.array(eig)[-r:,3:5])
    print('rank, fraction, projection, sparse, condition, forecast, first, last, spectral radius')
    print(np.array(rows))
    write('errors.csv','rank,train_energy_fraction,test_projection_error,test_sensor_error,sensor_condition,test_forecast_error,first_second_error,last_second_error,radius',rows)
    write('eigenvalues.csv','rank,real,imag,modulus,frequency_Hz,growth_per_s',eig)
    write('locations.csv','rank,order,x_m,y_m,component_0u_1v,zero_based_index',sensor_rows)
    # Persistence and a simple repetition of the last 20 training snapshots.
    pers=np.repeat(A[:,-1:],240,axis=1)
    rep=np.tile(A[:,-20:],(1,12))
    print('reference errors',rel(B,pers),rel(B,rep))
    write('baselines.csv','persistence_error,repeat20_error',[[rel(B,pers),rel(B,rep)]])
    def frame(M):return np.linalg.norm(B-M,axis=0)/np.linalg.norm(B,axis=0)
    # Transverse component, (x,y) = (0.80,0.205) m
    i=2*(20*101+50)+1
    write('trace_test.csv','t_s,reference_v_prime,forecast_v_prime,sensed_v_prime,forecast_relative_error,sensed_relative_error,repeat20_relative_error',
          np.c_[t[480:],B[i],model[i],sensors[i],frame(model),frame(sensors),frame(rep)])
    # One sided Welch SPOD. Each spatial point has equal weight. Divide by point
    # count so that the trace integrates to a spatial mean squared speed fluctuation.
    N=120; hop=N//2; w=windows.hann(N,sym=False)
    starts=np.arange(0,480-N+1,hop); nb=len(starts); npoint=A.shape[0]//2
    freq=np.fft.rfftfreq(N,1/fs)
    D=np.stack([np.fft.rfft(A[:,i:i+N]*w,axis=1) for i in starts],axis=2)
    D*=np.sqrt(1/(fs*(w@w)*nb*npoint))
    D[:,1:-1]*=np.sqrt(2.)
    lam=[]; shapes=[]
    for j,f in enumerate(freq):
        Q=D[:,j,:]
        vals,V=np.linalg.eigh(Q.conj().T@Q)
        assert vals[0]>=-1e-12
        lam.append(np.maximum(vals[::-1],0.))
        mode=Q@V[:,-1]/np.sqrt(vals[-1])
        mode*=np.exp(-1j*np.angle(mode[np.argmax(abs(mode))]))
        assert np.isclose(np.linalg.norm(mode),1)
        shapes.append(mode)
    lam=np.array(lam)
    trace=lam.sum(axis=1)
    f0,P=welch(A,fs,window=w,nperseg=N,noverlap=hop,detrend=False,axis=1)
    np.testing.assert_allclose(trace,P.sum(axis=0)/npoint,rtol=2e-9,atol=1e-17)
    check=sum(np.sum((A[:,j:j+N]*w)**2) for j in starts)/(nb*npoint*(w@w))
    np.testing.assert_allclose(trace.sum()*fs/N,check,rtol=1e-12)
    print('spectral integral',check,'peak',freq[trace.argmax()],'Hz')
    print('leading share at 3, 6, 9 Hz',lam[[6,12,18],0]/trace[[6,12,18]])
    write('spectrum.csv','Hz,total,'+','.join(['lambda'+str(j+1) for j in range(nb)]),np.c_[freq,trace,lam])
    # Also test the peak with a longer Welch window.
    for N in (60,120,240):
        f,P=welch(A,fs,nperseg=N,noverlap=N//2,window='hann',detrend=False,axis=1)
        print('window length, peak frequency',N,f[P.sum(axis=0).argmax()])
    np.savez_compressed('model.npz',**store)
    np.savez_compressed('plots.npz',ref=B,pred=model,sensed=sensors,spod=np.array(shapes)[[6,12,18]],piv=store['piv'])
if __name__=='__main__':main()

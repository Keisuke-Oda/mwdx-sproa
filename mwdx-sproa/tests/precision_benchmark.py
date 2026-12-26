"""Reproducible synthetic comparison; frequencies are nominal-offset hypotheses."""
import csv
import time
import numpy as np
from scipy.signal import freqz, firwin
from sproa import matrix_pencil
from precision import fit_precision, consensus, stable_candidates, choose_rows

def fit(y, fs, order, mode):
    try:
        return matrix_pencil(y,fs,order,min(64,len(y)//2)) if mode=="legacy" else fit_precision(y,fs,order)
    except (ValueError, np.linalg.LinAlgError):
        return None

def main():
    assert choose_rows(600,12)==200
    assert choose_rows(300,12)==100
    assert choose_rows(600,12,90)==90
    rng=np.random.default_rng(630)
    f0=np.array([.239,-.197,-.895,.584,-.110,-.079])
    rows=[]
    with open("synthetic_benchmark.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["cn0_target_dbhz","rate","mode","order","trials","both_within_8mHz","median_error_mHz","elapsed_s"])
        for cn in [10,18,25]:
            for fs,mode in [(10,"legacy"),(10,"auto"),(5,"auto")]:
                n=60*fs;t=np.arange(n)/fs
                errs={o:[] for o in [7,9,11,12]}
                start=time.perf_counter()
                for trial in range(30):
                    trial_rng=np.random.default_rng(630+1000*cn+trial)
                    noise_rng=np.random.default_rng(630+100000*cn+100*trial+fs)
                    power=np.array([30,28,24,24,cn,cn])
                    y=np.exp(2j*np.pi*(np.outer(t,f0)+trial_rng.random(6)))@10**(power/20)
                    y+=np.sqrt(fs/2)*(noise_rng.standard_normal(n)+1j*noise_rng.standard_normal(n))
                    for o in errs:
                        r=fit(y,fs,o,mode)
                        if r is not None:
                            e=np.min(abs(r.beta_iq_hz[:,None]-f0[-2:]),axis=0)
                            if max(e)<=.008: errs[o].extend(e*1000)
                for o,e in errs.items():
                    row=[cn,fs,mode,o,30,len(e)//2,round(float(np.median(e)),3) if e else "",round(time.perf_counter()-start,3)]
                    w.writerow(row);print(row)
    noise_counts=[[],[]]
    for _ in range(100):
        fs=5;n=300;y=np.sqrt(fs/2)*(rng.standard_normal(n)+1j*rng.standard_normal(n))
        fits={o:fit(y,fs,o,"auto") for o in range(6,13)}
        noise_counts[0].append(len(consensus(fits)))
        noise_counts[1].append(len(stable_candidates(y,fs,fits)))
    print("noise only candidates/window:",np.mean(noise_counts,axis=1))
    taps=firwin(1601,2.25,fs=100,window=("kaiser",8.6))
    f,h=freqz(taps,worN=65536,fs=100)
    print("filter passband min/max dB",20*np.log10(abs(h[f<=2])).min(),20*np.log10(abs(h[f<=2])).max())
    print("filter stopband >=2.5Hz peak dB",20*np.log10(abs(h[f>=2.5])).max())
if __name__=="__main__": main()

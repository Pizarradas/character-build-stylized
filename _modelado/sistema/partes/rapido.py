# El numpy de Blender viene sin libreria de algebra: multiplicar matrices grandes ocupaba tres cuartas partes de la exportacion.
# La misma cuenta, por trozos que caben en la memoria rapida y en varios hilos. No cambia el resultado.
from concurrent.futures import ThreadPoolExecutor
HILOS_=int(os.environ.get("CAST_HILOS",0)) or max(1,min(8,(os.cpu_count() or 2)//2)); TROZO_=2048
def gram_(X):
    """X@X.T"""
    F=len(X); L=range(0,X.shape[1],TROZO_)
    def uno(h):
        G=np.zeros((F,F))
        for j in L[h::HILOS_]:
            B=X[:,j:j+TROZO_].copy()
            for i in range(0,F,64): G[i:i+64,i:]+=B[i:i+64]@B[i:].T
        return G
    with ThreadPoolExecutor(HILOS_) as e: G=sum(e.map(uno,range(HILOS_)))
    return np.triu(G)+np.triu(G,1).T
def comprime_(X,U,n,tol,maxk):
    """(K, U[:,:K].T@X): los primeros componentes que dejan el error de las n primeras columnas por debajo de tol"""
    F=len(X); L=range(0,X.shape[1],TROZO_); R=[None]*len(L); B=[[] for _ in L]; K=0; tope=min(maxk,F)
    while True:
        k1=min(K+6,tope); Uk=U[:,K:k1].copy(); UT=Uk.T.copy()
        def uno(q):
            j=L[q]; T=X[:,j:j+TROZO_]
            if R[q] is None: R[q]=T[:,:max(0,min(TROZO_,n-j))].copy()
            b=(T.T.copy()@Uk).T.copy(); B[q].append(b); r=R[q]; m=[]
            for i in range(k1-K): r-=np.outer(UT[i],b[i,:r.shape[1]]); m.append(np.abs(r).max() if r.size else 0.)
            return m
        with ThreadPoolExecutor(HILOS_) as e: M=np.max(list(e.map(uno,range(len(L)))),0)
        for i,x in enumerate(M):
            if x<tol: return K+i+1,np.concatenate([np.concatenate(b) for b in B],1)[:K+i+1]
        K=k1
        if K>=tope: return K,np.concatenate([np.concatenate(b) for b in B],1)

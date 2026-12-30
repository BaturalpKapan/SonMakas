import numpy as np
def load(n): return np.frombuffer(open('dikis_tmp/%s.bin'%n,'rb').read(), dtype='>u2').reshape(505,505).astype(np.int64)
def z(a, x, y, ox, oy):
    c=(x-ox)/100; r=(y-oy)/100; c0=int(np.floor(c)); r0=int(np.floor(r)); fc=c-c0; fr=r-r0
    c1=min(c0+1,504); r1=min(r0+1,504)
    v=a[r0,c0]*(1-fc)*(1-fr)+a[r0,c1]*fc*(1-fr)+a[r1,c0]*(1-fc)*fr+a[r1,c1]*fc*fr
    return (v-32768)*100/128
O={'L3':(25570,-75605.863612),'AgZemin':(75970,-75610)}

import sys,zlib,struct,base64
d=open(sys.argv[1],'rb').read()
p=8;idat=b'';
while p<len(d):
    n,t=struct.unpack('>I4s',d[p:p+8]);c=d[p+8:p+8+n];p+=12+n
    if t==b'IHDR':w,h,bd,ct,_,_,il=struct.unpack('>IIBBBBB',c)
    if t==b'IDAT':idat+=c
bpp={6:4,2:3}[ct];raw=zlib.decompress(idat);s=w*bpp;rows=[];prev=bytearray(s);o=0
for y in range(h):
    f=raw[o];line=bytearray(raw[o+1:o+1+s]);o+=1+s
    for i in range(s):
        a=line[i-bpp] if i>=bpp else 0;b=prev[i];c=prev[i-bpp] if i>=bpp else 0
        if f==1:line[i]=(line[i]+a)&255
        elif f==2:line[i]=(line[i]+b)&255
        elif f==3:line[i]=(line[i]+((a+b)>>1))&255
        elif f==4:
            pa=abs(b-c);pb=abs(a-c);pc=abs(a+b-2*c)
            pr=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
            line[i]=(line[i]+pr)&255
    rows.append(line);prev=line
k=2;ow=w//k;oh=h//k;out=b''
for y in range(oh):
    r=rows[y*k];out+=b'\0'+b''.join(bytes(r[x*k*bpp:x*k*bpp+3]) for x in range(ow))
def ch(t,c):return struct.pack('>I',len(c))+t+c+struct.pack('>I',zlib.crc32(t+c))
png=b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',ow,oh,8,2,0,0,0))+ch(b'IDAT',zlib.compress(out,9))+ch(b'IEND',b'')
print(base64.b64encode(png).decode())

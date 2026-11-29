"""Read JVM class-file declarations without loading or executing classes (JVMS 4)."""
import struct

class Reader:
    def __init__(self,data): self.data=data; self.pos=0
    def take(self,n):
        if n<0 or self.pos+n>len(self.data): raise ValueError('Truncated class file')
        v=self.data[self.pos:self.pos+n];self.pos+=n;return v
    def u1(self):return self.take(1)[0]
    def u2(self):return struct.unpack('>H',self.take(2))[0]
    def u4(self):return struct.unpack('>I',self.take(4))[0]
    def end(self):
        if self.pos!=len(self.data):raise ValueError('Unexpected trailing class/attribute data')

def mutf8(b):
    # Class files encode NUL and supplementary characters using modified UTF-8.
    return b.replace(b'\xc0\x80',b'\x00').decode('utf-8','surrogatepass').encode('utf-16','surrogatepass').decode('utf-16','surrogatepass')

def method_descriptor(s):
    primitives={'B':'byte','C':'char','D':'double','F':'float','I':'int','J':'long','S':'short','Z':'boolean','V':'void'}
    def typ(i,allow_void=False):
        arrays=0
        while i<len(s) and s[i]=='[':arrays+=1;i+=1
        if i>=len(s):raise ValueError('Invalid descriptor '+s)
        c=s[i];i+=1
        if c=='L':
            end=s.find(';',i)
            if end<=i:raise ValueError('Invalid object descriptor '+s)
            name=s[i:end].replace('/','.');i=end+1
        elif c in primitives and (c!='V' or (allow_void and arrays==0)):name=primitives[c]
        else:raise ValueError('Invalid type descriptor '+s)
        return name+'[]'*arrays,i
    if not s.startswith('('):raise ValueError('Not a method descriptor '+s)
    args=[];i=1
    while i<len(s) and s[i]!=')':
        t,i=typ(i);args.append(t)
    if i>=len(s):raise ValueError('Unterminated method descriptor '+s)
    ret,i=typ(i+1,True)
    if i!=len(s):raise ValueError('Trailing descriptor '+s)
    return args,ret

FLAGS={1:'public',2:'private',4:'protected',8:'static',16:'final',32:'synchronized',64:'bridge',128:'varargs',256:'native',1024:'abstract',2048:'strictfp',4096:'synthetic'}
def parse(data):
    r=Reader(data)
    if r.u4()!=0xcafebabe:raise ValueError('Invalid JVM class magic')
    minor,major=r.u2(),r.u2();count=r.u2();cp=[None]*count;i=1
    while i<count:
        tag=r.u1()
        if tag==1:cp[i]=(tag,mutf8(r.take(r.u2())))
        elif tag in (3,4):r.take(4)
        elif tag in (5,6):r.take(8);i+=1
        elif tag in (7,8,16,19,20):cp[i]=(tag,r.u2())
        elif tag in (9,10,11,12,17,18):r.take(4)
        elif tag==15:r.take(3)
        else:raise ValueError('Unknown constant pool tag '+str(tag))
        i+=1
    def get(n,tag):
        if not 0<n<len(cp) or cp[n] is None or cp[n][0]!=tag:raise ValueError('Bad constant pool reference')
        return cp[n][1]
    def utf(n):return get(n,1)
    def cls(n):return utf(get(n,7)).replace('/','.') if n else None
    def attrs(rr):
        for _ in range(rr.u2()):
            name=utf(rr.u2());yield name,Reader(rr.take(rr.u4()))
    access=r.u2();owner=cls(r.u2());parent=cls(r.u2());interfaces=[cls(r.u2()) for _ in range(r.u2())]
    for _ in range(r.u2()):
        r.take(6)
        for name,attr in attrs(r):pass
    methods=[]
    for _ in range(r.u2()):
        flags=r.u2();name=utf(r.u2());desc=utf(r.u2());params,ret=method_descriptor(desc)
        m={'owner':owner,'name':name,'descriptor':desc,'parameter_types':params,'return_type':ret,'access_flags':flags,'modifiers':[v for k,v in FLAGS.items() if flags&k],'visibility':next((v for k,v in FLAGS.items() if k in (1,2,4) and flags&k),'package'),'kind':'constructor' if name=='<init>' else 'initializer' if name=='<clinit>' else 'method','generic_signature':None,'exceptions':[],'parameter_names':None}
        for key,a in attrs(r):
            if key=='Signature':m['generic_signature']=utf(a.u2());a.end()
            elif key=='Exceptions':m['exceptions']=[cls(a.u2()) for _ in range(a.u2())];a.end()
            elif key=='MethodParameters':
                names=[]
                for _ in range(a.u1()):
                    n=a.u2();a.u2();names.append(utf(n) if n else None)
                a.end();m['parameter_names']=names
            elif key=='Deprecated':a.end();m['deprecated']=True
        m['display']=owner+'#'+name+'('+', '.join(params)+') : '+ret
        methods.append(m)
    generic=None
    for key,a in attrs(r):
        if key=='Signature':generic=utf(a.u2());a.end()
    r.end();return {'name':owner,'superclass':parent,'interfaces':interfaces,'access_flags':access,'classfile_version':[major,minor],'generic_signature':generic,'methods':methods}

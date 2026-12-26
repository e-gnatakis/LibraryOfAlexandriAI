"""Independent direct exact oracle for the fixed shifted-square-product example."""
from fractions import Fraction as F

ROOT_BOX=((F(0),F(1)),(F(-1),F(1)))
def wire(x):return {"num":x.numerator,"den":x.denominator}
def boxwire(box):return [{"lower":wire(a),"upper":wire(b)} for a,b in box]
def coeff(k,box,shift=F(0)):
    (a,b),(c,d)=box
    A,B=k*a-1,k*b-1
    C,D=2*c+1,2*d+1
    return [[u*v-shift for v in (C*C,C*D,D*D)] for u in (A*A,A*B,B*B)]
def matrixwire(m):return [[wire(x) for x in row] for row in m]
def expected(k,shift=F(0)):
    """Direct affine formula on each box, never producer normalization/subdivision."""
    leaves=[]
    def visit(path,box):
        m=coeff(k,box,shift)
        proved=min(v for row in m for v in row)>=0
        if proved or len(path)==8:
            leaves.append({"path":path,"box":boxwire(box),"status":"BERNSTEIN_NONNEGATIVE" if proved else "UNRESOLVED","coefficients":matrixwire(m)})
            return
        axis=len(path)%2
        a,b=box[axis]; mid=(a+b)/2
        for bit,interval in (("0",(a,mid)),("1",(mid,b))):
            child=list(box);child[axis]=interval
            visit(path+bit,tuple(child))
    visit("",ROOT_BOX)
    return leaves

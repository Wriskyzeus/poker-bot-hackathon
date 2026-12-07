from math import sqrt, erf

def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z*sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return c-h, c+h

def two_prop_z(k1, n1, k2, n2):
    p1, p2 = k1/n1, k2/n2
    pp = (k1+k2)/(n1+n2)
    se = sqrt(pp*(1-pp)*(1/n1+1/n2))
    z = (p2-p1)/se
    p = 2*(1-0.5*(1+erf(abs(z)/sqrt(2))))
    return p2-p1, z, p

def n_needed(p1, p2, za=1.96, zb=0.8416):
    return (za+zb)**2*(p1*(1-p1)+p2*(1-p2))/((p2-p1)**2)

print("Wilson 95% CI for 20/40:", [round(x,3) for x in wilson(20,40)])
print("Wilson 95% CI for 31/40:", [round(x,3) for x in wilson(31,40)])
print("Wilson 95% CI for 34/40:", [round(x,3) for x in wilson(34,40)])
# V3.1 vs V3.2 totals, all 200 and excluding Caller (160)
print("V3.1 vs V3.2 /200:", [round(v,3) for v in two_prop_z(148,200,162,200)])
print("V3.1 vs V3.2 excl Caller /160:", [round(v,3) for v in two_prop_z(108,160,122,160)])
# V3.2 vs V3.3 combined dev+holdout
print("V3.2 vs V3.3 /400:", [round(v,3) for v in two_prop_z(316,400,318,400)])
print("V3.2 vs V3.3 excl Caller /320:", [round(v,3) for v in two_prop_z(236,320,238,320)])
# Aggressive V3.1->V3.2 34 -> 31 of 40
print("Aggressive 34 vs 31 /40:", [round(v,3) for v in two_prop_z(34,40,31,40)])
for (a,b) in [(0.65,0.75),(0.70,0.75),(0.75,0.80),(0.50,0.60)]:
    print(f"n per version to detect {a}->{b} at 80% power:", round(n_needed(a,b)))

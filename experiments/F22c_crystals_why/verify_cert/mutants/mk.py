import sys,os
src=open('/mnt/data/xdev-cache/f22cverify/clone2/experiments/F22c_crystals_why/E1/f22c_e1.py').read()
R={
'm1_zns_theta2_sign_in_Theta':('if kind == "zns": return (th3 ** 3 + th4 ** 3 - th2 ** 3) / 2\n    return th3 ** 3 ','if kind == "zns": return (th3 ** 3 + th4 ** 3 + th2 ** 3) / 2\n    return th3 ** 3 '),
'm2_cscl_ThetaInv_th4_to_th2':('if kind == "cscl": return f * (th3 ** 3 - th4 ** 3)','if kind == "cscl": return f * (th3 ** 3 - th2 ** 3)'),
'm3_TAIL_x1e-30':('TAIL = 80 * arb(T) ** 4 * (-PI * T / 4).exp()','TAIL = 80 * arb(T) ** 4 * (-PI * T / 4).exp() * arb(10)**-30'),
'm4_M_from_crystal':('M = arb(F("z3", acb(sig)).real.upper())','M = arb(F(kind, acb(sig)).abs_upper())'),
'm5_Madelung_target_1e-6':('arb("1.76267477307")','arb("1.76267577307")'),
'm6_zns_ThetaInv_th2_sign':('f * (th3 ** 3 + th2 ** 3 - th4 ** 3) / 2','f * (th3 ** 3 - th2 ** 3 - th4 ** 3) / 2'),
'm7_cscl_Cl_sign_Theta':('if kind == "cscl": return th3 ** 3 - th2 ** 3','if kind == "cscl": return th3 ** 3 + th2 ** 3'),
'm8_M_tiny_1':('M = arb(F("z3", acb(sig)).real.upper())','M = arb(1)'),
'f1_TAIL_zns_corrected_1e4_T4_e^{-3piT/16}':('TAIL = 80 * arb(T) ** 4 * (-PI * T / 4).exp()','TAIL = 10**4 * arb(T) ** 4 * (-3*PI * T / 16).exp()'),
'f2_M_200_(true_Z3<=106)':('M = arb(F("z3", acb(sig)).real.upper())','M = arb(200)'),
}
for k,(a,b) in R.items():
    assert src.count(a)==1,(k,src.count(a))
    open(f'/mnt/data/xdev-cache/f22cverify/mut_{k.split("_")[0]}.py','w').write(src.replace(a,b))

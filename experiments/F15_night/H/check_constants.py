"""F15-H (H1): Arb check of the constants hard-coded in rust/frustopt/src/interval.rs and of 3.65 > 36/pi^2."""
import struct, flint
from flint import arb
flint.ctx.prec = 400
def b(h): return struct.unpack(">d", bytes.fromhex(h))[0]
HI, LO = b("3FE62E42FEE00000"), b("3DEA39EF35793C76")
eps = arb(2).log() - arb(HI) - arb(LO)
print("ln2 - LN2_HI - LN2_LO =", eps.str(8), " in (0, 2e-26):", bool(eps > 0) and bool(eps < arb("2e-26")))
mant = struct.unpack('<Q', struct.pack('<d', HI))[0] & ((1 << 52) - 1)
tz = (mant & -mant).bit_length() - 1
print("LN2_HI =", HI.hex(), "significant bits:", 53 - tz, "-> k * LN2_HI exact for |k| < 2^%d" % (53 - (53 - tz)))
PI = 3.141592653589793
import math as _m
print("f64 PI < pi < next_up(PI):", bool(arb(PI) < arb.pi()), bool(arb.pi() < arb(_m.nextafter(PI, 4.0))))
print("3.65 > 36/pi^2 =", (36 / arb.pi() ** 2).str(10), bool(arb("3.65") > 36 / arb.pi() ** 2))
print("1.54296875^3 > 36/pi^2:", bool(arb(1.54296875) ** 3 > 36 / arb.pi() ** 2))
import math
print("17! < 2^53:", math.factorial(17) < 2 ** 53, " 0.35^17/17! * 1.42 < 1e-22:", bool(arb("0.35") ** 17 / math.factorial(17) * arb("1.42") < arb("1e-22")))
print("e^0.36 <= 1.44:", bool(arb("0.36").exp() <= arb("1.44")), " e^0.35 <= 1.42:", bool(arb("0.35").exp() <= arb("1.42")), " e^709 > 8e307:", bool(arb(709).exp() > arb("8e307")), " e^-720 < 2.2250738585072014e-308:", bool((-arb(720)).exp() < arb(2.2250738585072014e-308)))
print("ln-series tail factor: 1 - 0.1716^2 >= 0.97:", bool(1 - arb("0.1716") ** 2 >= arb("0.97")), "; max |s| = (sqrt2-1)/(sqrt2+1) =", ((arb(2).sqrt() - 1) / (arb(2).sqrt() + 1)).str(8))

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

compounds = ["MoN","MoC","Mo2N","Mo2C","CrN","MnN","Mn3N2"]

B = [407.2,374.9,337.2,322.7,224.2,387.1,330.1]
G = [285.6,259.0,161.6,180.6,100.1,127.9,125.7]
E = [694.5,631.6,417.9,456.5,261.3,345.7,334.6]

x = np.arange(len(compounds))
w = 0.25

plt.figure(figsize=(10,5))
plt.bar(x-w,B,w,label="Bulk modulus")
plt.bar(x,G,w,label="Shear modulus")
plt.bar(x+w,E,w,label="Young modulus")

plt.xticks(x,compounds)
plt.ylabel("Modulus (GPa)")
plt.legend()

plt.tight_layout()
plt.savefig("vrh_moduli_comparison.png",dpi=300)

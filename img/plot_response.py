import matplotlib.pyplot as plt
import ompy as om

# https://github.com/oslocyclotronlab/OCL_response_functions/tree/0439a4ddd024d5627edb7344ea78a9304c263c55/oscar2020/response_squarecut_50keV_10.000keV_efficiency.m
mat = om.Matrix(path="response_squarecut_50keV_10.000keV_efficiency.m")

fig, ax = plt.subplots(constrained_layout=True)
mat.plot(ax=ax, scale="log")
ax.set_ylabel("incident $E_\gamma$")
ax.set_xlabel("observed (simulated) $E_\gamma$")
fig.savefig("response.png")

fig, ax = plt.subplots(constrained_layout=True)
# the "Eg"=x-axis is the observed spectrum
mat.plot_projection(ax=ax, axis="Eg", Emin=3500, Emax=3500,
                    scale="log")
ax.set_xlim(0, 4e3)
ax.set_ylim(1e-4, None)
ax.set_ylabel("probability")
fig.savefig("response_py.png")

plt.show()

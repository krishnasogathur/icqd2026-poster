"""Four-ion scan in units of Gamma. Small Fock representation for inspection."""
import numpy as np
from scipy.optimize import root


def trap_modes(r, wx=40.0, eta=0.5):
    def separations(q):
        d = q[:, None] - q[None, :]
        np.fill_diagonal(d, np.inf)
        return d

    def force(q):
        d = separations(q)
        return q - (np.sign(d) / abs(d)**2).sum(axis=1)

    chain = root(force, [-1.44, -0.45, 0.45, 1.44])
    if not chain.success:
        raise RuntimeError(chain.message)
    w = abs(separations(chain.x))**-3
    lam, b = np.linalg.eigh(np.diag(w.sum(axis=1)) - w)
    b *= np.where(b[0] < 0, -1, 1)  # Same mode signs as Ada.
    if r <= np.sqrt(lam.max()):
        raise ValueError("Unstable transverse branch")
    nu = wx * np.sqrt(1 - lam/r**2)
    return nu, eta * b * np.sqrt(wx/nu)


def operators(r, cutoff, omega=28.5, delta=40.0, gamma=1.0):
    from qutip import basis, displace, num, qeye, tensor

    nu, eta_jm = trap_modes(r)
    units = [qeye(2)]*4 + [qeye(cutoff)]*4

    def embed(op, site):
        factors = units.copy()
        factors[site] = op
        return tensor(factors)

    # Spin basis |g>=|0>, |e>=|1>. The last four sites are modes.
    lower = basis(2, 0) * basis(2, 1).dag()
    H = sum(freq * embed(num(cutoff), 4+m) for m, freq in enumerate(nu))
    jumps = []
    for j in range(4):
        sm = embed(lower, j)
        D = tensor(units[:4] + [displace(cutoff, 1j*v) for v in eta_jm[j]])
        drive = sm.dag() * D
        H += delta * sm.dag()*sm + omega/2 * (drive + drive.dag())
        jumps.append(np.sqrt(gamma) * sm)
    return H, jumps

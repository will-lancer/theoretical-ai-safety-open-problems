The real log canonical threshold (RLCT) of a polynomial $f$ at a point is the learning coefficient of the loss $f$: minus the largest pole of $\int f(w)^z\varphi(w)\,dw$ near that point. Its multiplicity is the order of that pole.

There are two tasks. First, find an algorithm that computes the exact RLCT and multiplicity of any $f\in\mathbb{Q}[x,y,z]$ at a given point, with a proof of correctness and termination. Second, settle the computational complexity of deciding $\mathrm{rlct}_0(f)\le c$ for polynomials given in dense or sparse form.

The two-variable case is solved, in a number of steps quadratic in $\deg f$. Whether that bound is tight is open. Newton-nondegenerate cases are covered by toric methods (Lin 2011). Solutions limited to Newton-nondegenerate inputs, or heuristics with no proof, do not count.

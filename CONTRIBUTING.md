# Contributing

Keep the project status `planned` until executable reference cases and their
validation exist. Document only delivered capabilities and retain explicit
limits on every claim.

- Require an explicit metric and coordinate convention in every experiment.
- Reject non-SPD inputs by default; any regularization must be explicit and recorded.
- Separate covariance geometry from estimator quality, calibration and physical accuracy claims.
- Surface geodesics, translation surfaces and stability certification are outside this project.
- Keep raw measured datasets outside the repository unless their license and size permit inclusion.

Run `python -m unittest discover -s tests -v` after changing the scaffold.
Preserve concurrent work and do not force-push shared history.

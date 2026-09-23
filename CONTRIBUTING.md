# Contributing

The project is a bounded executable reference. Preserve the tested numerical
profile and document only delivered capabilities with explicit claim limits.

- Require an explicit metric and coordinate convention in every experiment.
- Reject non-SPD inputs by default; any regularization must be explicit and recorded.
- Separate covariance geometry from estimator quality, calibration and physical accuracy claims.
- Surface geodesics, translation surfaces and stability certification are outside this project.
- Keep raw measured datasets outside the repository unless their license and size permit inclusion.

Run `PYTHONPATH=src python -m unittest discover -s tests -v` and
`python scripts/check_installed.py` after changing the provider. The installed
gate requires NumPy 2.4.3, setuptools >=77 and wheel. On PowerShell, set
`$env:PYTHONPATH='src'` before source tests.
Preserve concurrent work and do not force-push shared history.

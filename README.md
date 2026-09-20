# Covariance Geometry and Geodesic Testbed

Part of **Notation Systems' computational instrumentation and evidence infrastructure** for industrial and cyber-physical systems.

[Stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md) · [Component role and interfaces](docs/STACK_ROLE.md)

**Status: planned.** Research scaffold concerning geometry of symmetric positive-definite covariance matrices.
This repository does not yet provide a covariance-processing library.

The current contents are a project declaration, scope documentation and scaffold
checks. Those checks validate repository metadata and status; they do not
validate a numerical algorithm or establish physical accuracy.

## Check the scaffold

```sh
python -m unittest discover -s tests -v
```

See [scope and exclusions](docs/SCOPE.md) and
[contributor invariants](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).

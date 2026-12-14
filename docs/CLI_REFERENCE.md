# EnvDoctor CLI Reference

## Help Output

```text
usage: envdoctor [-h] [--version] {check,init,doctor} ...

Diagnose .env drift, secret hygiene, and local developer toolchain health.

positional arguments:
  {check,init,doctor}
    check              Compare .env against .env.example and check hygiene
    init               Generate a redacted .env.example from .env
    doctor             Run full .env + local toolchain diagnostic

options:
  -h, --help           show this help message and exit
  --version            show program's version number and exit
```

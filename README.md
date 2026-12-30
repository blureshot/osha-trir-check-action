# OSHA 300A rate check

Check OSHA 300A summary totals and calculate TRIR, DART and LTIR.

## Input and scope

UTF-8 CSV: hours,G,H,I,J,total. Use one establishment-year per row, positive whole hours and nonnegative case counts (up to 14 digits). G is deaths, H days-away cases, I restricted or transferred cases and J other recordable cases. Supply an independent total such as the sum of M categories. Rates per 200,000 hours use G+H+I+J, H+I and H respectively. LTIR here means days-away cases only. This simplified schema cannot certify a filing.

## Workflow

Set path to one file in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/osha-trir-check-action@v1
        id: audit
        with:
          path: data/input.csv
```

## Local check

```sh
python3 check.py tests/sample.csv
python3 -m unittest discover -s tests -v
```

## Reference

[OSHAVerify](https://oshaverify.com/) | [Usage guide](https://blureshot.github.io/osha-trir-check-action/)

MIT license. See [LICENSE](LICENSE).

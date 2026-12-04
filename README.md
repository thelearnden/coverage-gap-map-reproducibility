# TheLearnDen Coverage Map: reproduce the subject chart

Recreate the subject comparison in the [TheLearnDen Free-Resource Coverage Map](https://thelearnden.com/research/coverage-gap-map/), for England, Years 1–10. This repository contains the reproduction code and documentation, not the dataset or the site code.

1. Download the original ZIP from the [Zenodo record, DOI 10.5281/zenodo.24801199](https://doi.org/10.5281/zenodo.24801199). Keep the ZIP intact.
2. From a clean checkout, with Python 3.9 or later, run:

```sh
python3 reproduce.py /path/to/thelearnden-free-resource-coverage-map-2026.zip
```

No packages, API keys or internet access are needed to run the script once the ZIP is downloaded. The script checks the SHA-256 and reads only the edition's aggregate CSV and metric-definition JSON. It writes `output/coverage.svg` and `output/subject-summary.csv`. The SVG is a logo-free reconstruction of the public chart's figures, not a byte-identical copy of the branded PNG. To replay the other archived edition, add `--edition 2026-08-24`.

| Subject | Included topics | Three or fewer under the strict audit | Three or fewer by free, no-account card labels |
| --- | ---: | ---: | ---: |
| English | 279 | 134 (48.0%) | 113 (40.5%) |
| Science | 288 | 109 (37.8%) | 49 (17.0%) |
| Maths | 381 | 120 (31.5%) | 96 (25.2%) |

The two measures are distinct. Card labels are not strict verification. The figures describe the archived TheLearnDen catalogue, not the wider web or paywalls. The method is documented in [DATA.md](DATA.md).

## Data licence and citation

TheLearnDen Research Lab (2026). *TheLearnDen Free-Resource Coverage Map: 24 and 30 August 2026 archival editions (England, Years 1–10).* Zenodo. [10.5281/zenodo.24801199](https://doi.org/10.5281/zenodo.24801199).

The archived aggregate dataset is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). That data licence does not cover TheLearnDen brand marks. No brand assets are included in this repository.

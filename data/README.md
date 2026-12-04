# Data notes

`indicators.csv` contains one row per indicator observation. `metadata.json` records the publisher, source URL, unit, frequency, retrieval date, and calculation method.

## Confidence labels

- `verified`: the value has been checked against a named NRB or NSO publication.
- `derived`: the value is calculated from a published figure or growth rate. The method is described in `metadata.json`; check the underlying source before relying on it.
- `approximate`: the value has not yet been verified against the original publication. Do not cite it as an official statistic.

Blank values are treated as missing, not as zero. The API exposes the confidence label for each observation and reports whether a selected range contains derived or approximate values.

## Before using these figures in research

The dataset is a curated demonstration, not an official statistical release. Some historical CPI, GDP, poverty, and literacy observations are still labelled approximate or derived. Replace those values only after checking the relevant NSO or NRB publication, and update the method and confidence label at the same time.

Source portals:
- Nepal Rastra Bank: https://www.nrb.org.np/nsdp/
- National Statistics Office: https://data.nsonepal.gov.np/en/

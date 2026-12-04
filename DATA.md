# Public input fields and calculation

The archive contains a CSV and a metric-definition JSON for each named edition. The script defaults to the 30 August edition used in the chart. Both editions' metadata use an underlying snapshot label of 24 August; it is not a claim about when each listing was last checked.

| CSV column | Meaning |
| --- | --- |
| year | Year-group identifier, year1 to year10 |
| subject | maths, english or science |
| topics | Number of included topics in this cell; denominator for both percentages |
| meanStrictVerifiedFree | Rounded mean of strict qualifying listings per topic |
| pctStrictGapThin | Share of topics with at most three strict qualifying listings, rounded to one decimal |
| meanDisplayFreeNoAccount | Rounded mean of listings labelled free with no account per topic |
| pctDisplayGapThin | Share of topics with at most three such listings, rounded to one decimal |

The JSON names the two measures in strictMetric and uiVisibleMetric and records the archive's definitions. The means are not used to calculate the chart. For each rounded cell percentage, the script finds the unique integer topic count that gives that percentage at the published precision; it rejects an ambiguous cell. It sums counts and denominators by subject, then divides and rounds only at the end. It never averages cell percentages.

The cutoff is three listings per topic, inclusive. The public archive is retained on Zenodo and is not copied into this repository.

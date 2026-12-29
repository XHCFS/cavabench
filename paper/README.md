# Journal source snapshot

These revised journal sources omit the lab and source annotations.
The [map](../results/MAP.md) follows the journal numbering through
Table S9, the recording inventory. The earlier benchmark draft and
its figures are in `historical/`.

`make figures` draws the six journal figures and checks the tabulated rows.
`make figure-ratios` and `make figures` use the typed Blosc rerun (1.40×).
`make paper` restores the byte-input plot (1.01×) to match the supplied
Figure 2 caption and builds both PDFs with Tectonic, which may need to download
fonts and packages on its first run.

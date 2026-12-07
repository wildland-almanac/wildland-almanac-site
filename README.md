# The Wildland Almanac — website

Static site for The Wildland Almanac, an open record of how forests, shrublands and grasslands change. **Release 2027.0**
has three products on [Source Cooperative](https://source.coop/wildland-almanac), listed everywhere in this order: California at 30 m
(26 properties, every water year 1985–2026), the contiguous U.S. at 30 m (24 properties, water years 1990–2026 snapshots) and the
world at 500 m (17 properties, calendar years 2003–2025). Release v2026.1 stays online beside it.

Live at **[wildlandalmanac.org](https://wildlandalmanac.org/)**.

Plain static HTML. No framework, no dependencies; the pages are either hand-written or written by the scripts in `_tools/`
(see below). Never hand-edit a generated page.

## Pages

| File | What it is | Made by |
|---|---|---|
| `index.html` | Landing page: the three products, the six 30 m themes, a CONUS biomass (`Carbon_AGB`) preview with a year slider, six cards | by hand |
| `data.html` | Every layer of the three products: units, years, caveats, masks, grids, license and citation | by hand |
| `explore.html` | **View the Maps: every layer, every year.** A product switch (California, CONUS, global), a year slider, and every layer deep-linked into the Source Cooperative COG viewer | by hand (the layer list is in its script) |
| `shows.html` | "What It Shows" hub: the three findings pages | `_tools/import_shows.py` from `_tools/pages/shows.tpl.html` |
| `shows-conus.html`, `shows-california.html`, `shows-global.html` | What the 2027.0 data show, with maps (`img/shows/<product>/`) and charts | `_tools/import_shows.py` (see below) |
| `benchmarking.html`, `bench-california.html`, `bench-conus.html`, `bench-global.html`, `bench-ca-*.html`, `bench-conus-*.html`, `bench-global-*.html` | **The 2027.0 benchmarks** (12-04): the hub, an overview per product (at-a-glance table, readings, map pairs) and one page per property (holds up / watch for / not for, charts, tests with the kind of evidence, known artifacts); images in `img/bench30/` | `forestsignal\wa_findings\bench30_build.py --site`; the hub's prose is `_tools/pages/benchmarking.tpl.html` |
| `bench-v2026-1.html`, `bench-agb.html`, `bench-cover.html`, `bench-disturbance.html`, `bench-dieoff.html`, `bench-water.html`, `bench-fire-*.html` | The earlier California v2026.1 benchmarks, kept online with a banner pointing to 2027.0 | `_tools/build_benchmarking.ps1` |
| `use.html` | Access instructions — stream, download one file, bulk sync — with ArcGIS / QGIS / Python / R examples | by hand |
| `about.html` | How the data are produced (limited methods), credits, history, contact | by hand |

## Public text: what the site may say about methods

The site, the READMEs and the PDFs give **limited methods**: what a reader needs to use the data, credit for the algorithms
and reference data the Almanac builds on (COLD/CCDC, Landsat, MODIS, RAP, USFS Tree Canopy Cover, airborne-lidar canopy height,
FIA, AmeriFlux, PRISM, MTBS, GEDI, Copernicus LC100, TerraClimate, FLUXNET, NLCD), and "machine learning" — never model types,
feature lists, settings or recipes that would let someone rebuild the data. Layer definitions (for example the fixed-precipitation
references) are fine; how a layer is computed is not. Never name a product the Almanac does better than.

## Assets and tooling

- `img/agb_2025_conus.png` — the homepage preview, rendered from the published CONUS `Carbon_AGB` 2025 COG (overview, viridis,
  0–300 Mg/ha, no-data −9999); the viewer button opens the same layer and range.
- `img/agb_2025_ca.png`, `img/agb_2023_global.png` — the View the Maps page's previews (with `agb_2025_conus.png`), one per
  product tab: the published `Carbon_AGB` COGs, viridis 0–300 Mg/ha, the global one warped from the MODIS sinusoidal grid to
  longitude/latitude for display (2023, the tab's default year; 2024–25 are provisional).
- `img/cecs_logo.png` — the Center for Ecosystem Climate Solutions wordmark (from the 2022 CECS DataBridge apps), on the
  homepage's "Where it comes from" block.
- `img/bp_2025_conus.png` — the 12-03 homepage preview (CONUS `Fire_BurnProb` 2025); no longer used.
- `img/fl_2025_ca.png` — the previous homepage map (v2026.1 flame length); no longer used.
- `img/bench/*.png` — the seven v2026.1 benchmarking figures, extracted from `WildlandAlmanac_CA_QualityBenchmarks.docx`.
- `img/bench30/*.png` — the map pairs and figures of the 2027.0 benchmark pages, copied by `bench30_build.py --site`.
- `img/shows/<product>/*.png` — the findings maps, copied by `import_shows.py`.
- `_tools/import_shows.py` — brings the "What It Shows" pages into the site. The findings pages are built outside this repo by
  the findings engines (`forestsignal\wa_findings\wf_build30.py` for CONUS and California, and the global
  `fd_build_pages.py`), as review mock-ups. The script drops the mock-up banner, wires the header, crumbs and footer to the site,
  copies only the maps each page uses, strips internal issue numbers, scrubs the embedded data, and **refuses to write a page that
  still carries an internal path, run id or name**. It also builds `shows.html`. Re-run it after every findings rebuild:
  ```powershell
  & 'C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe' _tools\import_shows.py `
    --conus <dir with wa_30m_findings_conus.html + maps30> --ca <dir with wa_30m_findings_ca.html + maps30ca> `
    --global <dir with wa_global_findings.html + maps>
  ```
- **The 2027.0 benchmark pages** are generated in the forestsignal repo, where their numbers are read from the benchmark runs:
  `wa_findings\bench30_content.py` (content), `bench30_build.py` (pages), `bench_maps.py` (map pairs). Build the review mock-up
  first (it renders the map pairs), then the site pages. Like `import_shows.py`, the site build **refuses to write a page that
  still carries an internal path, run id, issue number or name**. `--global` adds the global 500 m pages (on the site since
  12-04; leave it out and the hub shows global as in preparation):
  ```powershell
  $py = 'C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe'
  & $py -I C:\GitHub\forestsignal\wa_findings\bench30_build.py <mock-up dir>
  & $py -I C:\GitHub\forestsignal\wa_findings\bench30_build.py --site --global
  ```
- `_tools/build_benchmarking.ps1` — generates the v2026.1 pages (`bench-v2026-1.html` and the seven `bench-*.html`); since 12-04
  they are the earlier-release archive. **Their numbers live in this script, not in the generated HTML.** Edit here and re-run:
  ```powershell
  powershell -NoProfile -File _tools\build_benchmarking.ps1
  ```
- `_tools/build_bench.py` — an earlier staging generator (`_tools/bench/`, writes to `_tools/bench/out` only), superseded by
  `bench30_build.py`; its global 500 m numbers (`bench_global_data.json`) are read by the global page's content module.
- `_tools/check_site.py` — **run before every push**: every local link and anchor resolves, no placeholder links, no internal
  path, run id or name on any page; lists the pages that mention v2026.1 for a read-through.
  ```powershell
  & 'C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe' -I _tools\check_site.py
  ```
- `_tools/assets/site.css`, `charts.js` — the shared stylesheet and chart kit of the findings and staging pages.
- `.github/ISSUE_TEMPLATE/data_issue_report.md` — issue template for data-quality reports.
- `.nojekyll` — disables Jekyll processing. Must be created via *Add file → Create new file* in the
  GitHub web UI; the drag-uploader strips the leading dot.
- `CNAME` — the custom domain.

## Sources of truth

The site summarizes; the dataset READMEs and documentation PDFs on Source Cooperative are authoritative. **Each release has its
own PDF**: the current PDFs are v2026.1's and are to be renamed to say so, and new ones are written for 2027.0. When
that happens, update the links to them on this site: the fuels-landscape note in `use.html`, the footer of the v2026.1
benchmarking generator (`_tools/build_benchmarking.ps1`) and the hub template (`_tools/pages/benchmarking.tpl.html`). The dataset READMEs and `data.html` must stay in step: when a layer name, unit or convention changes, edit both.

## Deploying

GitHub Pages builds from `main`. Commit and push; the site updates in about a minute.

## The COG viewer

`explore.html` and the homepage preview deep-link to the [Source Cooperative COG viewer](https://github.com/source-cooperative/cog-viewer)
(Apache-2.0, static, browser-only), passing `rescale`, `colormap` and a per-layer `nodata`. It renders all three products,
including the global files on the MODIS sinusoidal grid (checked 2026-12-03). The base URL is a single constant near the top of
each page script, so serving a fork from this repo instead is a one-line change. Hosting our own fork was investigated on
2026-09-09 and **tabled**; see [`VIEWER_ROADMAP.md`](VIEWER_ROADMAP.md).

Contact: mgoulden@uci.edu

# High-tide flooding exposure in American Samoa

Code accompanying *Coastal Flood Risk in the Seismically Active Island of Tutuila, American Samoa* (Baizeau et al., Scientific Reports, in revision).

`as_htf_analysis.ipynb` computes sea-level rise projections for four vertical land motion (VLM) cases, converts high-tide flooding (HTF) frequencies into water levels above MHHW 2005, levels the Tutuila DEM to MHHW 2005, and maps still-water flood layers. Helper functions are in `utils.py`.

## Setup

1. Set `input_dir` and `output_dir` at the top of the notebook.
2. Place the input files below directly in `input_dir`.
3. Run the notebook from top to bottom. Outputs are written to `output_dir/slr_projections`, `output_dir/dem` and `output_dir/slr_maps`.

## Input files

| File | Description | Source | Link |
|---|---|---|---|
| `d056.nc` | Daily sea level, Pago Pago tide gauge (station 056) | University of Hawaiʻi Sea Level Center (UHSLC) | https://uhslc.soest.hawaii.edu/data/ |
| `1770000.nc` | Observed water level, Pago Pago (NOAA station 1770000), relative to MHHW | NOAA CO-OPS | https://www.tidesandcurrents.noaa.gov/api-helper/url-generator.html |
| `VLM.csv` | Modeled post-seismic vertical land motion | Han et al. (2019), *JGR Solid Earth* | https://doi.org/10.1029/2018JB017110 |
| `american_samoa_US_ITF_SLR_scenarios.nc` | Sea-level rise scenarios for American Samoa | US Interagency Task Force (Sweet et al., 2022) | https://sealevel.nasa.gov/task-force-scenario-tool?psmsl_id=539 |
| `htf_1770000/` | HTF frequency projections for station 1770000, one json file per water level (000–304 cm) per scenario and VLM case | Thompson et al. (2021), *Nature Climate Change* | https://doi.org/10.1038/s41558-021-01077-8 |
| `tutuila_original.tif` | 2022 topobathymetric lidar DEM, Tutuila (NAD83 ellipsoid heights, EPSG:6636) | NOAA NGS | https://www.fisheries.noaa.gov/inport/item/72145 |

GPS data (station ASPA) are read directly from the Nevada Geodetic Laboratory: https://geodesy.unr.edu/gps_timeseries/IGS20/tenv3/PA/ASPA.PA.tenv3

## Requirements

Python 3 with numpy, pandas, scipy, xarray, netcdf4, rioxarray and gdal.

## Mapping

The mapping cell produces one set of layers at a time. Choose the HTF frequency (`mhhw`, `1days`, `20days`, `50days`), VLM case (`modeled`, `linear`, `offset`, `no`) and scenarios (`low`, `int_low`, `int`, `int_high`, `high`) at the top of that cell. One scenario takes about 15 minutes.

## License

MIT

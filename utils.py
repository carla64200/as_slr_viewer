import json
import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.dates as mdates
from osgeo import gdal, ogr, osr
from scipy.optimize import curve_fit


# --- Sea-level time series ---------------------------------------------------

def seasonal_model(t, A, f, phi, C):
    return A * np.sin(2 * np.pi * f * t + phi) + C

def remove_climatology_and_nan(data):
    data_nonan = data.dropna(dim='time')
    t = mdates.date2num(data_nonan['time'])

    # Fit sinusoidal seasonal cycle (A=amplitude, f=frequency, phi=phase, C=offset)
    p0 = [2, 1/365, 0, 10]
    (A_fit, f_fit, phi_fit, C_fit), _ = curve_fit(seasonal_model, t, data_nonan.values, p0=p0)

    # Remove seasonal cycle
    seasonal_cycle = seasonal_model(t, A_fit, f_fit, phi_fit, C_fit)
    deseasonalized = data_nonan.values - seasonal_cycle

    data_ano = xr.DataArray(data=deseasonalized,
                            coords={'time': data_nonan['time']},
                            dims='time')
    return data_ano


# --- HTF levels ----------------------------------------------------------------

def get_level(path, scn, year, count, vlm):
    """Highest HTF water level (m) flooded on at least `count` days in `year` (p90)."""
    levels = ["%.3d" % i for i in range(305)]
    # Levels 000 to 304 (cm) corresponding to the HTF json files
    threshold = None

    for lev in levels:
        # Open file according to scenario and level.
        with open(f'{path}/{scn}_{vlm}/{lev}.json') as file:
            data = json.load(file)

        # Create DataFrame from json files of the 90th annual percentile of the level.
        df = pd.DataFrame.from_dict(data['annual_percentiles']['percentiles']['90'])

        # Set the index as time ranging from 2020 to 2100.
        date_index = pd.date_range('2020', periods=81, freq='YE').strftime('%Y')
        df = df.set_index(date_index)

        # Get the value of p90 corresponding to the year wanted.
        p90 = df[0].loc[year]

        if p90 >= count:  # p90 greater or equal than the number of days flooded, keep level.
            threshold = float(lev)

    if threshold is None:
        raise ValueError(f'No level reaches {count} flood days in {year} ({scn}, {vlm})')

    # conversion centimeters to meters
    threshold_meter = threshold / 100
    return threshold_meter


# --- Mapping -------------------------------------------------------------------

def get_raster_tutuila(dem1, scenario, projections):
    """Flood depth (cm, rounded to 10 cm) for each year of one scenario."""
    dem = dem1['DEM'].fillna(0)

    for proj, year in zip(projections[scenario], projections.index):
        demp = xr.where((dem > 0) & (dem < proj), (proj - dem) * 100, 0).astype(np.float32)
        demp1 = xr.where((demp > 0) & (demp <= 10), 10, np.round(demp, -1))
        dem1[scenario + str(year)] = demp1

    return dem1.drop_vars('DEM')

def get_layer(src_ds, band_names, out_dir):
    """Polygonize each raster band into a shapefile (field 'Flood' = depth in cm)."""
    drv = ogr.GetDriverByName("ESRI Shapefile")
    sp_ref = osr.SpatialReference()
    sp_ref.SetFromUserInput('epsg:6636')

    for i, name in enumerate(band_names):
        srcband = src_ds.GetRasterBand(i + 1)

        dst_ds = drv.CreateDataSource(out_dir + name + '.shp')
        dst_layer = dst_ds.CreateLayer(name, srs=sp_ref)

        fld = ogr.FieldDefn("Flood", ogr.OFTInteger)
        dst_layer.CreateField(fld)
        dst_field = dst_layer.GetLayerDefn().GetFieldIndex("Flood")

        gdal.Polygonize(srcband, srcband, dst_layer, dst_field, [], callback=None)
        del dst_ds  # flush each shapefile immediately after writing

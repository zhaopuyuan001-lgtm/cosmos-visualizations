"""Rebuild the 2024-05-10 storm table from NASA OMNI_HRO_1MIN.
Install cdflib and numpy. See DATA.md for attribution, time tags and limitations.
"""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlretrieve
import csv

from cdflib import CDF, cdfepoch
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'omni_hro_1min_20240501_v01.cdf'
URL = 'https://spdf.gsfc.nasa.gov/pub/data/omni/omni_cdaweb/hro_1min/2024/' + SOURCE.name
EXPECTED = '43742c60c61168ed03ea9aa6241693336672e5ba93283371cd458b914c15bb02'
START = np.datetime64('2024-05-10T12:00')
MINUTES = 24 * 60
# Native decimal precision in NASA's high resolution ASCII distribution.
FIELDS = (('flow_speed', 1), ('BZ_GSM', 2), ('Pressure', 2), ('SYM_H', 0), ('AE_INDEX', 0))

def load():
    if not SOURCE.is_file():
        urlretrieve(URL, SOURCE)
    digest = sha256(SOURCE.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f'NASA CDF checksum changed ({digest}). Review the new release first.')
    return CDF(SOURCE)

def table(source):
    epochs = cdfepoch.to_datetime(source.varget('Epoch'))
    minutes = np.arange(MINUTES + 1)
    mask = (epochs >= START) & (epochs <= START + np.timedelta64(MINUTES, 'm'))
    assert np.array_equal(epochs[mask], START + minutes.astype('timedelta64[m]'))
    # Wind supplies all valid plasma and field records in this specific time range.
    def data(key):
        return source.varget(key)[mask]

    imf, plasma = data('IMF'), data('PLS')
    assert np.all(np.isin(imf, [51, 99])) and np.all(np.isin(plasma, [51, 99]))
    assert np.array_equal(data('AE_INDEX'), data('AU_INDEX') - data('AL_INDEX'))
    pressure = 2e-6 * data('proton_density') * data('flow_speed')**2
    assert np.allclose(pressure[plasma == 51], data('Pressure')[plasma == 51], atol=.0051, rtol=0)
    expected = dict(flow_speed=421, BZ_GSM=130, Pressure=421, SYM_H=0, AE_INDEX=0)
    columns = [minutes]
    for name, digits in FIELDS:
        values = source.varget(name)[mask]
        meta = source.varattsget(name)
        missing = values == meta['FILLVAL']
        assert missing.sum() == expected[name]
        valid = values[~missing]
        assert np.all(np.isfinite(valid))
        assert np.all((valid >= meta['VALIDMIN']) & (valid <= meta['VALIDMAX']))
        columns.append(['' if gap else f'{x:.{digits}f}' for x, gap in zip(values, missing)])
        print(name, 'missing:', int(missing.sum()), 'range:', valid.min(), valid.max())
    return zip(*columns)

if __name__ == '__main__':
    rows = table(load())
    output = HERE / 'storm.csv'
    with output.open('w', encoding='ascii', newline='') as fp:
        writer = csv.writer(fp, lineterminator='\n')
        writer.writerow(['t', 'v', 'bz', 'p', 'sym', 'ae'])
        writer.writerows(rows)
    print(output.name, sha256(output.read_bytes()).hexdigest())

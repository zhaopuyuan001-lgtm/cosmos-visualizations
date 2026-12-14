"""Rebuild stars.csv from Belokurov (2026), doi:10.5281/zenodo.23627795.
Requires Python 3, numpy, pyarrow. The original catalogue and this derived
sample are licensed under CC BY-NC 4.0. See https://creativecommons.org/licenses/by-nc/4.0/
Gaia DR3, ESA/Gaia/DPAC; Andrae et al. 2023, doi:10.3847/1538-4365/acd53e.
"""
from hashlib import md5, sha256
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'halo_gse.parquet'
URL = 'https://zenodo.org/records/23627795/files/halo_gse.parquet'
EXPECTED_MD5 = '1c0533ce89d6d95ff67406dcf2a95f31'
N = 20000

# ICRS to Galactic, https://github.com/liberfa/erfa/blob/master/src/icrs2g.c
Q = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
              [ 0.4941094278755837, -0.4448296299600112,  0.7469822444972189],
              [-0.8676661490190047, -0.1980763734312015,  0.4559837761750669]])
# Gaia Collaboration, Drimmel et al. (2023), A&A 674 A37, section 3.1 and eq. 11.
R0 = 8.277  # kpc, adopt solar height 0
USUN, VSUN, WSUN = 9.3, 251.5, 8.59  # km/s, toward centre, prograde, North

def load():
    if not SOURCE.is_file():
        urlretrieve(URL, SOURCE)
    if md5(SOURCE.read_bytes()).hexdigest() != EXPECTED_MD5:
        raise ValueError('Unexpected parent catalogue checksum')
    table = pq.read_table(SOURCE)
    # Keep Gaia source IDs as 64-bit integers. Use double precision for physics.
    return {k: table[k].to_numpy().astype(np.int64 if k == 'source_id' else np.float64)
            for k in table.column_names}

def sample(d):
    p, e = d['parallax'], d['parallax_error']
    keep = ((p >= 0.5) & (e > 0) & (p > 10*e) & (d['ruwe'] < 1.4)
            & (d['radial_velocity_error'] < 10) & (d['feh'] < -1))
    # Parent field 'feh' stores the estimated [M/H], not a measurement of [Fe/H].
    idx = np.flatnonzero(keep)
    print(f'Parent {len(p)}, after quality and distance cuts {idx.size}')
    ids = d['source_id']
    idx = sorted(idx, key=lambda i: sha256(str(ids[i]).encode('ascii')).digest())[:N]
    return {k: a[idx] for k, a in d.items()}

def convert(d):
    a, delta = np.deg2rad(d['ra']), np.deg2rad(d['dec'])
    ca, sa, cd, sd = np.cos(a), np.sin(a), np.cos(delta), np.sin(delta)
    radial = np.array([ca*cd, sa*cd, sd])
    east = np.array([-sa, ca, np.zeros_like(a)])
    north = np.array([-ca*sd, -sa*sd, cd])
    # Distance in kpc from raw parallax in mas. Gaia pmra already includes cos(dec).
    dist = 1.0/d['parallax']
    x, y, z = Q @ (radial*dist)
    motion = east*d['pmra'] + north*d['pmdec']
    u, v, w = Q @ (motion*4.740470463533349*dist + radial*d['radial_velocity'])
    # X points out through the Sun, Y in the direction of rotation, Z north.
    X, Y, Z = R0 - x, y, z
    vx, vy, vz = -(u + USUN), v + VSUN, w + WSUN
    R = np.hypot(X, Y)
    vR = (X*vx + Y*vy)/R
    vphi = (X*vy - Y*vx)/R  # prograde positive
    return np.column_stack([X, Y, Z, vR, vphi, vz])

def main():
    stars = sample(load())
    coords = convert(stars)
    ids = stars['source_id']
    assert np.isfinite(coords).all() and len(np.unique(ids)) == N
    output = HERE / 'stars.csv'
    with output.open('w', encoding='ascii', newline='') as f:
        f.write('source_id,X,Y,Z,vR,vphi,vz,mh\n')
        for sid, (x,y,z,r,t,v), mh in zip(ids, coords, stars['feh']):
            f.write(f'{sid},{x:.4f},{y:.4f},{z:.4f},{r:.1f},{t:.1f},{v:.1f},{mh:.3f}\n')
    print('Output', N, 'rows, sha256', sha256(output.read_bytes()).hexdigest())

if __name__ == '__main__':
    main()

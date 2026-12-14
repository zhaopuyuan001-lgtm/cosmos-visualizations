"""Compare full output against astropy and exact source IDs."""
import numpy as np
from make_stars import HERE, sample, load, convert
from astropy.coordinates import SkyCoord
from astropy import units as units

s=sample(load())
n=convert(s)
c=SkyCoord(ra=s['ra']*units.deg, dec=s['dec']*units.deg,
           pm_ra_cosdec=s['pmra']*units.mas/units.yr,
           pm_dec=s['pmdec']*units.mas/units.yr,
           radial_velocity=s['radial_velocity']*units.km/units.s,
           distance=units.kpc/s['parallax']).galactic
x,y,z=c.cartesian.xyz.to_value(units.kpc)
u,v,w=c.velocity.d_xyz.to_value(units.km/units.s)
p=np.arctan2(y,8.277-x)
r=-(u+9.3)*np.cos(p)+(v+251.5)*np.sin(p)
t=(u+9.3)*np.sin(p)+(v+251.5)*np.cos(p)
a=np.column_stack([8.277-x,y,z,r,t,w+8.59])
err=np.abs(a-n).max(axis=0)
print('maximum absolute differences with Astropy',err)
assert (err[:3]<1e-6).all() and (err[3:]<2e-4).all()
path=HERE/'stars.csv'
ids=np.loadtxt(path,delimiter=',',usecols=[0],skiprows=1,dtype=np.int64)
assert np.array_equal(ids,s['source_id']) and len(ids)==len(set(ids))==20000
csv=np.loadtxt(path,delimiter=',',skiprows=1,usecols=range(1,8))
err=np.abs(csv-np.column_stack([n,s['feh']])).max(axis=0)
print('maximum absolute CSV rounding errors',err)
assert (err[:3]<=.00005).all() and (err[3:6]<=.05).all() and err[6]<=.0005
assert np.all(s['parallax']>=.5) and np.all(s['parallax']/s['parallax_error']>10)
assert np.all(s['radial_velocity_error']<10) and np.all(s['ruwe']<1.4)
assert np.all(s['feh']<-1)
# Ensure that the independently rebuilt catalogue is the shipped catalogue.
document=(HERE/'index.html').read_text(encoding='utf-8')
start='<script id="catalog" type="text/plain">'
inline=document.split(start,1)[1].split('</script>',1)[0]
assert inline.strip()==path.read_text(encoding='ascii').strip()
print('Validation passed. Number of unique IDs',len(ids))

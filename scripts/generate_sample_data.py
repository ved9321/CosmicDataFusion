#!/usr/bin/env python3
"""
Generate sample astronomical data files for testing
"""
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.table import Table
from datetime import datetime, timedelta
import os

def generate_sample_fits(output_dir='data', n_objects=100):
    """Generate a sample FITS file with astronomical data"""
    
    print(f"Generating FITS file with {n_objects} objects...")
    
    np.random.seed(42)
    
    # Generate data
    data = {
        'OBJECT_ID': [f'OBJ_{i:05d}' for i in range(n_objects)],
        'RA': np.random.uniform(0, 360, n_objects),
        'DEC': np.random.uniform(-90, 90, n_objects),
        'MAG_V': np.random.uniform(12, 20, n_objects),
        'MAG_V_ERR': np.random.uniform(0.01, 0.1, n_objects),
        'MAG_B': np.random.uniform(12, 21, n_objects),
        'MAG_R': np.random.uniform(11, 19, n_objects),
        'FLUX_JY': np.random.uniform(0.1, 10, n_objects),
        'FLUX_ERR_JY': np.random.uniform(0.01, 1, n_objects),
        'DISTANCE_PC': np.random.uniform(10, 1000, n_objects),
        'PARALLAX_MAS': 1000.0 / np.random.uniform(10, 1000, n_objects),
        'PMRA': np.random.uniform(-50, 50, n_objects),
        'PMDEC': np.random.uniform(-50, 50, n_objects),
        'RV_KMS': np.random.uniform(-200, 200, n_objects),
        'SPEC_TYPE': np.random.choice(['O', 'B', 'A', 'F', 'G', 'K', 'M'], n_objects),
    }
    
    # Create astropy Table
    table = Table(data)
    
    # Create primary HDU with header
    primary_hdu = fits.PrimaryHDU()
    primary_hdu.header['TELESCOP'] = 'Sample Telescope'
    primary_hdu.header['INSTRUME'] = 'Sample Instrument'
    primary_hdu.header['OBSERVER'] = 'Dr. Test Observer'
    primary_hdu.header['DATE-OBS'] = datetime.now().isoformat()
    primary_hdu.header['EQUINOX'] = 2000.0
    primary_hdu.header['RADECSYS'] = 'ICRS'
    primary_hdu.header['OBJECT'] = 'Sample Field'
    primary_hdu.header['EXPTIME'] = 300.0
    primary_hdu.header['FILTER'] = 'V'
    
    # Create table HDU
    table_hdu = fits.BinTableHDU(table)
    table_hdu.name = 'CATALOG'
    
    # Create HDU list and write to file
    hdul = fits.HDUList([primary_hdu, table_hdu])
    
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, 'sample_catalog.fits')
    hdul.writeto(filepath, overwrite=True)
    
    print(f"✅ FITS file created: {filepath}")
    return filepath

def generate_sample_csv(output_dir='data', n_objects=100):
    """Generate a sample CSV file with astronomical data"""
    
    print(f"Generating CSV file with {n_objects} objects...")
    
    np.random.seed(42)
    
    # Generate timestamps
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(hours=i) for i in range(n_objects)]
    
    data = {
        'object_id': [f'VAR_{i:05d}' for i in range(n_objects)],
        'ra': np.random.uniform(83.0, 84.0, n_objects),  # Around Orion
        'dec': np.random.uniform(21.5, 22.5, n_objects),
        'observation_date': dates,
        'magnitude': 15 + 2 * np.sin(np.linspace(0, 4*np.pi, n_objects)) + np.random.normal(0, 0.1, n_objects),
        'magnitude_error': np.random.uniform(0.05, 0.15, n_objects),
        'filter_band': np.random.choice(['V', 'B', 'R', 'I'], n_objects),
        'exposure_time': np.random.choice([60, 120, 300, 600], n_objects),
        'seeing_arcsec': np.random.uniform(0.8, 2.5, n_objects),
        'airmass': np.random.uniform(1.0, 2.0, n_objects),
        'sky_background': np.random.uniform(18, 21, n_objects),
    }
    
    df = pd.DataFrame(data)
    
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, 'sample_timeseries.csv')
    df.to_csv(filepath, index=False)
    
    print(f"✅ CSV file created: {filepath}")
    return filepath

def generate_multi_band_photometry(output_dir='data', n_objects=50):
    """Generate multi-band photometry data"""
    
    print(f"Generating multi-band photometry for {n_objects} objects...")
    
    np.random.seed(123)
    
    # Known galaxy cluster coordinates (roughly Coma Cluster area)
    ra_center = 194.95
    dec_center = 27.98
    radius = 1.0  # degrees
    
    data = {
        'object_id': [f'GAL_{i:05d}' for i in range(n_objects)],
        'ra': ra_center + np.random.uniform(-radius, radius, n_objects),
        'dec': dec_center + np.random.uniform(-radius, radius, n_objects),
        'mag_u': np.random.uniform(18, 23, n_objects),
        'mag_g': np.random.uniform(17, 22, n_objects),
        'mag_r': np.random.uniform(16, 21, n_objects),
        'mag_i': np.random.uniform(16, 21, n_objects),
        'mag_z': np.random.uniform(15, 20, n_objects),
        'err_u': np.random.uniform(0.05, 0.2, n_objects),
        'err_g': np.random.uniform(0.03, 0.15, n_objects),
        'err_r': np.random.uniform(0.03, 0.15, n_objects),
        'err_i': np.random.uniform(0.03, 0.15, n_objects),
        'err_z': np.random.uniform(0.04, 0.18, n_objects),
        'redshift': np.random.uniform(0.01, 0.3, n_objects),
        'redshift_err': np.random.uniform(0.001, 0.01, n_objects),
        'morphology': np.random.choice(['E', 'S0', 'Sa', 'Sb', 'Sc', 'Irr'], n_objects),
    }
    
    df = pd.DataFrame(data)
    
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, 'sample_galaxies.csv')
    df.to_csv(filepath, index=False)
    
    print(f"✅ Multi-band photometry file created: {filepath}")
    return filepath

def main():
    """Generate all sample data files"""
    print("\n🌌 COSMIC Data Fusion - Sample Data Generator")
    print("=" * 60)
    
    output_dir = 'data'
    
    try:
        # Generate different types of sample data
        fits_file = generate_sample_fits(output_dir, n_objects=150)
        csv_file = generate_sample_csv(output_dir, n_objects=200)
        galaxy_file = generate_multi_band_photometry(output_dir, n_objects=75)
        
        print("\n" + "=" * 60)
        print("✅ All sample data files generated successfully!")
        print("=" * 60)
        print("\nGenerated files:")
        print(f"  1. {fits_file} - FITS catalog with stellar data")
        print(f"  2. {csv_file} - CSV time series with variable stars")
        print(f"  3. {galaxy_file} - CSV with galaxy photometry")
        print("\nYou can now upload these files through the web interface:")
        print("  http://localhost:8501")
        print("\nOr use the API directly:")
        print("  curl -X POST http://localhost:8000/ingest/file/ \\")
        print("    -F 'file=@data/sample_catalog.fits' \\")
        print("    -F 'project_id=1' \\")
        print("    -F 'telescope=Sample Telescope'")
        
    except Exception as e:
        print(f"\n❌ Error generating sample data: {e}")

if __name__ == "__main__":
    main()

"""
Data Ingestion Engine for COSMIC Data Fusion
Handles FITS, CSV files, and external queries (Gaia, SIMBAD)
"""
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.table import Table
from astroquery.gaia import Gaia
from astroquery.simbad import Simbad
from typing import Dict, List, Optional, Union
import os
from datetime import datetime
from backend.harmonizer import AstroHarmonizer


class DataIngestionEngine:
    """
    Service for ingesting astronomical data from multiple sources
    """
    
    def __init__(self):
        self.harmonizer = AstroHarmonizer()
        self.supported_formats = ['fits', 'csv', 'tsv']
    
    def ingest_fits(self, filepath: str) -> pd.DataFrame:
        """
        Ingest data from a FITS file
        
        Parameters:
        -----------
        filepath : str
            Path to FITS file
        
        Returns:
        --------
        pd.DataFrame : Extracted data
        """
        try:
            with fits.open(filepath) as hdul:
                # Try to extract data from the first table extension
                for hdu in hdul:
                    if isinstance(hdu, (fits.BinTableHDU, fits.TableHDU)):
                        table = Table.read(hdu)
                        df = table.to_pandas()
                        
                        # Extract header metadata
                        metadata = dict(hdu.header)
                        df.attrs['fits_metadata'] = metadata
                        
                        return df
                
                # If no table found, try primary HDU
                if hdul[0].data is not None:
                    data = hdul[0].data
                    if len(data.shape) == 2:  # 2D array
                        df = pd.DataFrame(data)
                    else:
                        df = pd.DataFrame({'data': data.flatten()})
                    
                    metadata = dict(hdul[0].header)
                    df.attrs['fits_metadata'] = metadata
                    return df
                    
        except Exception as e:
            print(f"Error reading FITS file {filepath}: {e}")
            return pd.DataFrame()
    
    def ingest_csv(self, filepath: str, delimiter: str = ',') -> pd.DataFrame:
        """
        Ingest data from a CSV/TSV file
        
        Parameters:
        -----------
        filepath : str
            Path to CSV file
        delimiter : str
            Delimiter character
        
        Returns:
        --------
        pd.DataFrame : Extracted data
        """
        try:
            df = pd.read_csv(filepath, delimiter=delimiter)
            return df
        except Exception as e:
            print(f"Error reading CSV file {filepath}: {e}")
            return pd.DataFrame()
    
    def query_gaia_dr3(
        self,
        ra: float,
        dec: float,
        radius: float = 0.1,
        max_results: int = 100
    ) -> pd.DataFrame:
        """
        Query Gaia DR3 for objects around coordinates
        
        Parameters:
        -----------
        ra : float
            Right Ascension in degrees
        dec : float
            Declination in degrees
        radius : float
            Search radius in degrees
        max_results : int
            Maximum number of results
        
        Returns:
        --------
        pd.DataFrame : Gaia data
        """
        try:
            # Perform cone search
            coord = f"{ra} {dec}"
            j = Gaia.cone_search_async(
                coordinate=coord,
                radius=radius,
                verbose=False
            )
            result = j.get_results()
            
            # Convert to pandas DataFrame
            df = result.to_pandas()
            
            # Limit results
            if len(df) > max_results:
                df = df.head(max_results)
            
            # Add source information
            df['data_source'] = 'Gaia DR3'
            
            return df
            
        except Exception as e:
            print(f"Error querying Gaia DR3: {e}")
            return pd.DataFrame()
    
    def query_simbad(
        self,
        object_name: str = None,
        ra: float = None,
        dec: float = None,
        radius: float = 0.1
    ) -> pd.DataFrame:
        """
        Query SIMBAD for astronomical objects
        
        Parameters:
        -----------
        object_name : str, optional
            Name of the object
        ra : float, optional
            Right Ascension in degrees (for cone search)
        dec : float, optional
            Declination in degrees (for cone search)
        radius : float
            Search radius in degrees
        
        Returns:
        --------
        pd.DataFrame : SIMBAD data
        """
        try:
            # Configure SIMBAD to return more fields
            custom_simbad = Simbad()
            custom_simbad.add_votable_fields(
                'ra(d)', 'dec(d)', 'pmra', 'pmdec', 'plx', 'rv_value',
                'flux(V)', 'flux(B)', 'otype', 'sp'
            )
            
            if object_name:
                result = custom_simbad.query_object(object_name)
            elif ra is not None and dec is not None:
                from astropy.coordinates import SkyCoord
                from astropy import units as u
                coord = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs')
                result = custom_simbad.query_region(coord, radius=radius*u.deg)
            else:
                return pd.DataFrame()
            
            if result is None:
                return pd.DataFrame()
            
            # Convert to pandas DataFrame
            df = result.to_pandas()
            df['data_source'] = 'SIMBAD'
            
            return df
            
        except Exception as e:
            print(f"Error querying SIMBAD: {e}")
            return pd.DataFrame()
    
    def standardize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize column names across different data sources
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input DataFrame
        
        Returns:
        --------
        pd.DataFrame : DataFrame with standardized column names
        """
        # Common column name mappings
        column_map = {
            # RA/Dec variations
            'RA': 'ra',
            'ra_deg': 'ra',
            'ra_degrees': 'ra',
            'ra_d': 'ra',
            'right_ascension': 'ra',
            'DEC': 'dec',
            'dec_deg': 'dec',
            'dec_degrees': 'dec',
            'dec_d': 'dec',
            'declination': 'dec',
            
            # Parallax
            'parallax': 'plx',
            'plx_mas': 'plx',
            
            # Proper motion
            'pmra': 'pm_ra',
            'pmdec': 'pm_dec',
            
            # Magnitude
            'mag': 'magnitude',
            'vmag': 'magnitude',
            'phot_g_mean_mag': 'magnitude',
            
            # Other common fields
            'source_id': 'id',
            'designation': 'name',
            'main_id': 'name'
        }
        
        # Rename columns
        df = df.rename(columns={
            old: new for old, new in column_map.items() if old in df.columns
        })
        
        return df
    
    def generate_mock_fits_data(self, n_objects: int = 50) -> pd.DataFrame:
        """
        Generate mock astronomical data (for testing)
        
        Parameters:
        -----------
        n_objects : int
            Number of mock objects to generate
        
        Returns:
        --------
        pd.DataFrame : Mock data
        """
        np.random.seed(42)
        
        data = {
            'object_id': [f'OBJ_{i:05d}' for i in range(n_objects)],
            'ra': np.random.uniform(0, 360, n_objects),
            'dec': np.random.uniform(-90, 90, n_objects),
            'magnitude': np.random.uniform(10, 20, n_objects),
            'magnitude_error': np.random.uniform(0.01, 0.1, n_objects),
            'flux_jy': np.random.uniform(0.1, 10, n_objects),
            'flux_error_jy': np.random.uniform(0.01, 1, n_objects),
            'distance_pc': np.random.uniform(10, 1000, n_objects),
            'parallax_mas': np.random.uniform(1, 100, n_objects),
            'pm_ra': np.random.uniform(-50, 50, n_objects),
            'pm_dec': np.random.uniform(-50, 50, n_objects),
            'rv_kms': np.random.uniform(-200, 200, n_objects),
            'object_type': np.random.choice(['star', 'galaxy', 'nebula'], n_objects),
            'filter_band': np.random.choice(['V', 'B', 'R', 'I', 'g', 'r'], n_objects),
        }
        
        df = pd.DataFrame(data)
        
        # Add timestamp
        df['observation_date'] = pd.date_range(
            start='2023-01-01',
            periods=n_objects,
            freq='D'
        )
        
        return df
    
    def prepare_for_database(
        self,
        df: pd.DataFrame,
        project_id: int,
        observation_metadata: Dict
    ) -> Dict[str, List]:
        """
        Prepare ingested data for database insertion
        
        Parameters:
        -----------
        df : pd.DataFrame
            Ingested data
        project_id : int
            Project ID
        observation_metadata : Dict
            Metadata for the observation
        
        Returns:
        --------
        Dict : Prepared data with 'observation' and 'data_points' keys
        """
        # Standardize column names
        df = self.standardize_column_names(df)
        
        # Harmonize coordinates
        if 'ra' in df.columns and 'dec' in df.columns:
            df = self.harmonizer.harmonize_dataframe(df)
        
        # Prepare observation record
        observation = {
            'project_id': project_id,
            'observation_date': observation_metadata.get('observation_date', datetime.utcnow()),
            'telescope': observation_metadata.get('telescope', 'Unknown'),
            'instrument': observation_metadata.get('instrument', 'Unknown'),
            'filter_band': observation_metadata.get('filter_band'),
            'exposure_time': observation_metadata.get('exposure_time'),
            'target_name': observation_metadata.get('target_name'),
            'object_type': observation_metadata.get('object_type'),
            'equinox': observation_metadata.get('equinox', 'J2000'),
            'coordinate_system': 'ICRS',
            'source_file': observation_metadata.get('source_file'),
            'file_format': observation_metadata.get('file_format'),
            'metadata_json': observation_metadata.get('additional_metadata', {})
        }
        
        # Prepare data points
        data_points = []
        for _, row in df.iterrows():
            # Convert extra_data values to JSON-serializable types
            extra_data = {}
            for k, v in row.items():
                if k not in ['ra', 'dec', 'ra_icrs_deg', 'dec_icrs_deg']:
                    # Convert pandas Timestamp to string
                    if hasattr(v, 'isoformat'):
                        extra_data[k] = v.isoformat()
                    elif isinstance(v, (np.integer, np.floating)):
                        extra_data[k] = float(v)
                    elif pd.isna(v):
                        extra_data[k] = None
                    else:
                        extra_data[k] = v
            
            point = {
                'ra_degrees': row.get('ra_icrs_deg', row.get('ra', 0)),
                'dec_degrees': row.get('dec_icrs_deg', row.get('dec', 0)),
                'original_ra': row.get('ra'),
                'original_dec': row.get('dec'),
                'original_coord_system': observation_metadata.get('original_coord_system', 'ICRS'),
                'magnitude': row.get('magnitude'),
                'magnitude_error': row.get('magnitude_error'),
                'distance_meters': row.get('distance_meters'),
                'parallax_arcsec': row.get('plx', row.get('parallax_mas')) / 1000.0 if 'plx' in row or 'parallax_mas' in row else None,
                'pm_ra': row.get('pm_ra'),
                'pm_dec': row.get('pm_dec'),
                'radial_velocity_ms': row.get('rv_kms', row.get('rv_value')) * 1000.0 if 'rv_kms' in row or 'rv_value' in row else None,
                'quality_flag': 'good',
                'extra_data': extra_data
            }
            data_points.append(point)
        
        return {
            'observation': observation,
            'data_points': data_points
        }
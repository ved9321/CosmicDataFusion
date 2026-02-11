"""
AstroHarmonizer: Standardizes astronomical data to ICRS coordinates and SI units
"""
import numpy as np
from astropy import units as u
from astropy.coordinates import SkyCoord, ICRS, FK5, Galactic
from astropy.time import Time
from typing import Dict, Tuple, Optional, List
import pandas as pd


class AstroHarmonizer:
    """
    Harmonizes astronomical data by converting coordinates to ICRS (J2000)
    and all physical quantities to SI units (meters, watts)
    """
    
    def __init__(self):
        self.supported_coord_systems = ['icrs', 'fk5', 'galactic', 'fk4']
        self.supported_equinoxes = ['J2000', 'B1950', 'J2000.0', 'B1950.0']
    
    def convert_to_icrs(
        self,
        ra: float,
        dec: float,
        coord_system: str = 'icrs',
        equinox: str = 'J2000',
        unit: str = 'deg'
    ) -> Tuple[float, float]:
        """
        Convert coordinates to ICRS (J2000) system
        
        Parameters:
        -----------
        ra : float
            Right Ascension
        dec : float
            Declination
        coord_system : str
            Original coordinate system ('icrs', 'fk5', 'galactic', 'fk4')
        equinox : str
            Equinox of the original coordinates (e.g., 'J2000', 'B1950')
        unit : str
            Unit of input coordinates ('deg' or 'hourangle,deg')
        
        Returns:
        --------
        tuple : (ra_icrs, dec_icrs) in degrees
        """
        try:
            # Parse equinox
            if equinox.upper() in ['J2000', 'J2000.0']:
                equinox_time = 'J2000'
            elif equinox.upper() in ['B1950', 'B1950.0']:
                equinox_time = 'B1950'
            else:
                equinox_time = 'J2000'  # default
            
            # Create SkyCoord object
            if coord_system.lower() == 'icrs':
                coord = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs')
            elif coord_system.lower() == 'fk5':
                coord = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='fk5', equinox=equinox_time)
            elif coord_system.lower() == 'fk4':
                coord = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='fk4', equinox=equinox_time)
            elif coord_system.lower() == 'galactic':
                coord = SkyCoord(l=ra*u.deg, b=dec*u.deg, frame='galactic')
            else:
                # Default to ICRS
                coord = SkyCoord(ra=ra*u.deg, dec=dec*u.deg, frame='icrs')
            
            # Convert to ICRS
            coord_icrs = coord.transform_to(ICRS())
            
            return coord_icrs.ra.deg, coord_icrs.dec.deg
            
        except Exception as e:
            print(f"Error converting coordinates: {e}")
            # Return original coordinates if conversion fails
            return ra, dec
    
    def distance_to_meters(
        self,
        distance: float,
        unit: str = 'pc'
    ) -> float:
        """
        Convert distance to meters (SI unit)
        
        Parameters:
        -----------
        distance : float
            Distance value
        unit : str
            Unit of distance ('pc', 'kpc', 'Mpc', 'ly', 'au', 'm', 'km')
        
        Returns:
        --------
        float : Distance in meters
        """
        try:
            unit_map = {
                'pc': u.pc,
                'kpc': u.kpc,
                'mpc': u.Mpc,
                'ly': u.lightyear,
                'au': u.au,
                'km': u.km,
                'm': u.m
            }
            
            unit_obj = unit_map.get(unit.lower(), u.pc)
            distance_quantity = distance * unit_obj
            return distance_quantity.to(u.m).value
            
        except Exception as e:
            print(f"Error converting distance: {e}")
            return distance
    
    def flux_to_watts(
        self,
        flux: float,
        unit: str = 'Jy',
        frequency: Optional[float] = None
    ) -> float:
        """
        Convert flux to watts (SI unit)
        
        Parameters:
        -----------
        flux : float
            Flux value
        unit : str
            Unit of flux ('Jy', 'mJy', 'uJy', 'erg/s/cm2', 'W/m2')
        frequency : float, optional
            Frequency in Hz (needed for some conversions)
        
        Returns:
        --------
        float : Flux in watts
        """
        try:
            if unit.lower() == 'jy':
                # Jansky to W/m²/Hz, then integrate over bandwidth (assume 1 Hz)
                flux_si = flux * u.Jy
                flux_wm2hz = flux_si.to(u.W / (u.m**2 * u.Hz))
                # For simplicity, multiply by 1 Hz bandwidth
                return flux_wm2hz.value
            elif unit.lower() == 'mjy':
                return (flux * u.mJy).to(u.W / (u.m**2 * u.Hz)).value
            elif unit.lower() == 'ujy':
                return (flux * u.microJy).to(u.W / (u.m**2 * u.Hz)).value
            elif unit.lower() == 'erg/s/cm2':
                # erg/s/cm² to W/m²
                flux_wm2 = (flux * u.erg / u.s / u.cm**2).to(u.W / u.m**2)
                return flux_wm2.value
            elif unit.lower() == 'w/m2':
                return flux
            else:
                return flux
                
        except Exception as e:
            print(f"Error converting flux: {e}")
            return flux
    
    def magnitude_to_flux(
        self,
        magnitude: float,
        filter_band: str = 'V',
        zero_point: Optional[float] = None
    ) -> float:
        """
        Convert magnitude to flux density in Jansky
        
        Parameters:
        -----------
        magnitude : float
            Apparent magnitude
        filter_band : str
            Filter band (e.g., 'V', 'B', 'R', 'I')
        zero_point : float, optional
            Zero point flux in Jansky (if not provided, use standard values)
        
        Returns:
        --------
        float : Flux density in Jansky
        """
        # Standard zero points in Jansky (approximate)
        zero_points = {
            'U': 1810,
            'B': 4260,
            'V': 3640,
            'R': 3080,
            'I': 2550,
            'J': 1600,
            'H': 1080,
            'K': 667,
            'g': 3730,
            'r': 4490,
            'i': 4760,
            'z': 4810
        }
        
        if zero_point is None:
            zero_point = zero_points.get(filter_band, 3640)  # default to V band
        
        # F = F0 * 10^(-magnitude/2.5)
        flux_jy = zero_point * 10**(-magnitude / 2.5)
        return flux_jy
    
    def harmonize_dataframe(
        self,
        df: pd.DataFrame,
        ra_col: str = 'ra',
        dec_col: str = 'dec',
        coord_system: str = 'icrs',
        equinox: str = 'J2000'
    ) -> pd.DataFrame:
        """
        Harmonize an entire DataFrame of astronomical data
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input DataFrame
        ra_col : str
            Column name for Right Ascension
        dec_col : str
            Column name for Declination
        coord_system : str
            Original coordinate system
        equinox : str
            Equinox of coordinates
        
        Returns:
        --------
        pd.DataFrame : Harmonized DataFrame with new columns
        """
        df = df.copy()
        
        # Convert coordinates
        icrs_coords = [
            self.convert_to_icrs(row[ra_col], row[dec_col], coord_system, equinox)
            for _, row in df.iterrows()
        ]
        
        df['ra_icrs_deg'] = [coord[0] for coord in icrs_coords]
        df['dec_icrs_deg'] = [coord[1] for coord in icrs_coords]
        
        # Convert distances if present
        if 'distance' in df.columns and 'distance_unit' in df.columns:
            df['distance_meters'] = df.apply(
                lambda row: self.distance_to_meters(row['distance'], row['distance_unit']),
                axis=1
            )
        elif 'distance_pc' in df.columns:
            df['distance_meters'] = df['distance_pc'].apply(
                lambda x: self.distance_to_meters(x, 'pc')
            )
        
        # Convert flux if present
        if 'flux' in df.columns and 'flux_unit' in df.columns:
            df['flux_watts'] = df.apply(
                lambda row: self.flux_to_watts(row['flux'], row['flux_unit']),
                axis=1
            )
        
        # Convert magnitudes to flux if present
        if 'magnitude' in df.columns:
            filter_band = df['filter_band'].iloc[0] if 'filter_band' in df.columns else 'V'
            df['flux_jy'] = df['magnitude'].apply(
                lambda mag: self.magnitude_to_flux(mag, filter_band)
            )
        
        return df
    
    def parallax_to_distance(self, parallax_mas: float) -> float:
        """
        Convert parallax (in milliarcseconds) to distance in parsecs
        
        Parameters:
        -----------
        parallax_mas : float
            Parallax in milliarcseconds
        
        Returns:
        --------
        float : Distance in parsecs
        """
        if parallax_mas > 0:
            return 1000.0 / parallax_mas  # distance in parsecs
        return np.nan

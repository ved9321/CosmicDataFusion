"""
Database models for COSMIC Data Fusion platform
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Project(Base):
    """Astronomical research project"""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text)
    pi_name = Column(String(255))  # Principal Investigator
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    observations = relationship("Observation", back_populates="project", cascade="all, delete-orphan")


class Observation(Base):
    """Individual astronomical observation session"""
    __tablename__ = "observations"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    
    # Observation metadata
    observation_date = Column(DateTime, nullable=False, index=True)
    telescope = Column(String(255))
    instrument = Column(String(255))
    filter_band = Column(String(50))  # e.g., "V", "R", "I", "g", "r", "i"
    exposure_time = Column(Float)  # in seconds
    
    # Target information
    target_name = Column(String(255), index=True)
    object_type = Column(String(100))  # e.g., "star", "galaxy", "nebula"
    
    # Coordinate system info
    equinox = Column(String(20), default="J2000")  # e.g., "J2000", "B1950"
    coordinate_system = Column(String(20), default="ICRS")
    
    # Data quality
    seeing = Column(Float)  # arcseconds
    airmass = Column(Float)
    
    # File information
    source_file = Column(String(500))
    file_format = Column(String(20))  # "FITS" or "CSV"
    
    # Additional metadata as JSON
    metadata_json = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="observations")
    data_points = relationship("DataPoint", back_populates="observation", cascade="all, delete-orphan")


class DataPoint(Base):
    """Individual astronomical data point with standardized coordinates"""
    __tablename__ = "data_points"
    
    id = Column(Integer, primary_key=True, index=True)
    observation_id = Column(Integer, ForeignKey("observations.id"), nullable=False, index=True)
    
    # Standardized coordinates (ICRS, J2000)
    ra_degrees = Column(Float, nullable=False, index=True)  # Right Ascension in degrees
    dec_degrees = Column(Float, nullable=False, index=True)  # Declination in degrees
    
    # Original coordinates (for reference)
    original_ra = Column(Float)
    original_dec = Column(Float)
    original_coord_system = Column(String(20))
    
    # Photometric data (standardized to SI units)
    flux_watts = Column(Float)  # Flux in Watts
    flux_error_watts = Column(Float)
    magnitude = Column(Float)
    magnitude_error = Column(Float)
    
    # Distance (standardized to meters)
    distance_meters = Column(Float)
    distance_error_meters = Column(Float)
    parallax_arcsec = Column(Float)  # if available
    
    # Spectroscopic data
    radial_velocity_ms = Column(Float)  # meters per second
    redshift = Column(Float)
    
    # Proper motion (mas/yr)
    pm_ra = Column(Float)
    pm_dec = Column(Float)
    
    # Time information
    mjd = Column(Float)  # Modified Julian Date
    observation_timestamp = Column(DateTime)
    
    # Quality flags
    quality_flag = Column(String(50))
    anomaly_score = Column(Float)  # From ML model
    is_anomaly = Column(Integer, default=0)  # 0 or 1
    
    # Additional data as JSON
    extra_data = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    observation = relationship("Observation", back_populates="data_points")

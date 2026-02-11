"""
COSMIC Data Fusion - FastAPI Backend
Main application with REST API endpoints
"""
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import pandas as pd
import json
import os

from backend.database import get_db, init_db
from backend import models
from backend.ingestion import DataIngestionEngine
from backend.harmonizer import AstroHarmonizer
from backend.ml_anomaly import AnomalyDetector, analyze_anomalies
from pydantic import BaseModel

# Initialize FastAPI app
app = FastAPI(
    title="COSMIC Data Fusion API",
    description="Standardize and harmonize fragmented astronomical datasets",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ingestion_engine = DataIngestionEngine()
harmonizer = AstroHarmonizer()
anomaly_detector = AnomalyDetector()

# Pydantic models for API
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    pi_name: Optional[str] = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    pi_name: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ObservationResponse(BaseModel):
    id: int
    project_id: int
    observation_date: datetime
    telescope: Optional[str]
    instrument: Optional[str]
    target_name: Optional[str]
    
    class Config:
        from_attributes = True

class DataPointResponse(BaseModel):
    id: int
    observation_id: int
    ra_degrees: float
    dec_degrees: float
    magnitude: Optional[float]
    distance_meters: Optional[float]
    is_anomaly: int
    anomaly_score: Optional[float]
    
    class Config:
        from_attributes = True

class CoordinateConvert(BaseModel):
    ra: float
    dec: float
    coord_system: str = "icrs"
    equinox: str = "J2000"

class QueryGaia(BaseModel):
    ra: float
    dec: float
    radius: float = 0.1
    max_results: int = 100

class QuerySimbad(BaseModel):
    object_name: Optional[str] = None
    ra: Optional[float] = None
    dec: Optional[float] = None
    radius: float = 0.1


# Database initialization endpoint
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print("COSMIC Data Fusion API started successfully!")


# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "message": "COSMIC Data Fusion API",
        "status": "online",
        "version": "1.0.0"
    }


# Project endpoints
@app.post("/projects/", response_model=ProjectResponse)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new astronomical project"""
    db_project = models.Project(
        name=project.name,
        description=project.description,
        pi_name=project.pi_name
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@app.get("/projects/", response_model=List[ProjectResponse])
async def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all projects"""
    projects = db.query(models.Project).offset(skip).limit(limit).all()
    return projects


@app.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a specific project"""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@app.delete("/projects/{project_id}")
async def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete a project and all its data"""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db.delete(project)
    db.commit()
    return {"message": f"Project {project_id} deleted successfully"}


# Observation endpoints
@app.get("/observations/", response_model=List[ObservationResponse])
async def list_observations(
    project_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List observations, optionally filtered by project"""
    query = db.query(models.Observation)
    if project_id:
        query = query.filter(models.Observation.project_id == project_id)
    observations = query.offset(skip).limit(limit).all()
    return observations


@app.get("/observations/{observation_id}", response_model=ObservationResponse)
async def get_observation(observation_id: int, db: Session = Depends(get_db)):
    """Get a specific observation"""
    observation = db.query(models.Observation).filter(
        models.Observation.id == observation_id
    ).first()
    if not observation:
        raise HTTPException(status_code=404, detail="Observation not found")
    return observation


# Data points endpoints
@app.get("/data-points/", response_model=List[DataPointResponse])
async def list_data_points(
    observation_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """List data points, optionally filtered by observation"""
    query = db.query(models.DataPoint)
    if observation_id:
        query = query.filter(models.DataPoint.observation_id == observation_id)
    data_points = query.offset(skip).limit(limit).all()
    return data_points


@app.get("/data-points/anomalies/")
async def get_anomalies(
    observation_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """Get only anomalous data points"""
    query = db.query(models.DataPoint).filter(models.DataPoint.is_anomaly == 1)
    if observation_id:
        query = query.filter(models.DataPoint.observation_id == observation_id)
    anomalies = query.offset(skip).limit(limit).all()
    return anomalies


# Data ingestion endpoints
@app.post("/ingest/mock-data/")
async def ingest_mock_data(
    project_id: int,
    n_objects: int = 50,
    db: Session = Depends(get_db)
):
    """Ingest mock astronomical data for testing"""
    # Check if project exists
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Generate mock data
    df = ingestion_engine.generate_mock_fits_data(n_objects)
    
    # Prepare for database
    observation_metadata = {
        'observation_date': datetime.utcnow(),
        'telescope': 'Mock Telescope',
        'instrument': 'Mock Instrument',
        'filter_band': 'V',
        'exposure_time': 300.0,
        'target_name': 'Mock Field',
        'object_type': 'mixed',
        'equinox': 'J2000',
        'source_file': 'mock_data.fits',
        'file_format': 'FITS'
    }
    
    prepared_data = ingestion_engine.prepare_for_database(
        df, project_id, observation_metadata
    )
    
    # Create observation
    observation = models.Observation(**prepared_data['observation'])
    db.add(observation)
    db.commit()
    db.refresh(observation)
    
    # Create data points
    data_points = []
    for point_data in prepared_data['data_points']:
        point = models.DataPoint(
            observation_id=observation.id,
            **point_data
        )
        data_points.append(point)
    
    db.bulk_save_objects(data_points)
    db.commit()
    
    return {
        "message": "Mock data ingested successfully",
        "observation_id": observation.id,
        "n_data_points": len(data_points)
    }


@app.post("/ingest/file/")
async def ingest_file(
    project_id: int = Form(...),
    file: UploadFile = File(...),
    telescope: str = Form("Unknown"),
    instrument: str = Form("Unknown"),
    target_name: str = Form("Unknown"),
    db: Session = Depends(get_db)
):
    """Ingest data from uploaded FITS or CSV file"""
    # 1. Verify project exists
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # 2. CREATE A LOCAL PATH DYNAMICALLY (Fixes your FileNotFoundError)
    # This finds your current folder and creates a 'data' subfolder
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, "data")
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        
    file_path = os.path.join(data_dir, file.filename)
    
    # 3. Save uploaded file
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")
    
    # 4. Ingest based on file type
    file_ext = file.filename.split('.')[-1].lower()
    try:
        if file_ext == 'fits':
            df = ingestion_engine.ingest_fits(file_path)
        elif file_ext in ['csv', 'tsv']:
            delimiter = '\t' if file_ext == 'tsv' else ','
            df = ingestion_engine.ingest_csv(file_path, delimiter)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
            
        if df is None or df.empty:
            raise HTTPException(status_code=400, detail="Failed to read file or file is empty")

        # 5. Prepare and save to DB (Rest of your original logic)
        observation_metadata = {
            'observation_date': datetime.utcnow(),
            'telescope': telescope,
            'instrument': instrument,
            'target_name': target_name,
            'equinox': 'J2000',
            'source_file': file.filename,
            'file_format': file_ext.upper()
        }
        
        prepared_data = ingestion_engine.prepare_for_database(
            df, project_id, observation_metadata
        )
        
        observation = models.Observation(**prepared_data['observation'])
        db.add(observation)
        db.commit()
        db.refresh(observation)
        
        data_points = [models.DataPoint(observation_id=observation.id, **pd) 
                      for pd in prepared_data['data_points']]
        
        db.bulk_save_objects(data_points)
        db.commit()
        
        return {
            "message": "File ingested successfully",
            "filename": file.filename,
            "observation_id": observation.id,
            "n_data_points": len(data_points)
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
    
# Harmonizer endpoints
@app.post("/harmonize/convert-coordinates/")
async def convert_coordinates(coord: CoordinateConvert):
    """Convert coordinates to ICRS system"""
    ra_icrs, dec_icrs = harmonizer.convert_to_icrs(
        coord.ra,
        coord.dec,
        coord.coord_system,
        coord.equinox
    )
    return {
        "original": {"ra": coord.ra, "dec": coord.dec, "system": coord.coord_system},
        "icrs": {"ra": ra_icrs, "dec": dec_icrs, "system": "ICRS"}
    }


# External query endpoints
@app.post("/query/gaia/")
async def query_gaia(query: QueryGaia):
    """Query Gaia DR3 catalog"""
    try:
        df = ingestion_engine.query_gaia_dr3(
            query.ra,
            query.dec,
            query.radius,
            query.max_results
        )
        return {
            "n_results": len(df),
            "data": df.to_dict(orient='records')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query/simbad/")
async def query_simbad(query: QuerySimbad):
    """Query SIMBAD catalog"""
    try:
        df = ingestion_engine.query_simbad(
            query.object_name,
            query.ra,
            query.dec,
            query.radius
        )
        return {
            "n_results": len(df),
            "data": df.to_dict(orient='records')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Anomaly detection endpoints
@app.post("/ml/detect-anomalies/{observation_id}")
async def detect_anomalies(observation_id: int, db: Session = Depends(get_db)):
    """Detect anomalies in an observation's data points"""
    # Get data points
    data_points = db.query(models.DataPoint).filter(
        models.DataPoint.observation_id == observation_id
    ).all()
    
    if not data_points:
        raise HTTPException(status_code=404, detail="No data points found for observation")
    
    # Convert to DataFrame
    df = pd.DataFrame([{
        'id': dp.id,
        'ra_degrees': dp.ra_degrees,
        'dec_degrees': dp.dec_degrees,
        'magnitude': dp.magnitude,
        'magnitude_error': dp.magnitude_error,
        'distance_meters': dp.distance_meters,
        'parallax_arcsec': dp.parallax_arcsec,
        'pm_ra': dp.pm_ra,
        'pm_dec': dp.pm_dec,
        'radial_velocity_ms': dp.radial_velocity_ms
    } for dp in data_points])
    
    # Detect anomalies
    df_with_anomalies = anomaly_detector.detect_anomalies(df)
    
    # Update database
    print(f"DEBUG: Unique predictions in DF: {df_with_anomalies['is_anomaly'].unique()}")
    print(f"DEBUG: Total anomalies found: {df_with_anomalies['is_anomaly'].sum()}")

    for _, row in df_with_anomalies.iterrows():
        dp = db.query(models.DataPoint).filter(models.DataPoint.id == row['id']).first()
        if dp:
            dp.is_anomaly = int(row['is_anomaly'])
            dp.anomaly_score = float(row['anomaly_score'])
    
    db.commit()
    
    # Generate summary
    summary = analyze_anomalies(df_with_anomalies)
    
    return {
        "observation_id": observation_id,
        "summary": summary
    }


@app.get("/ml/anomaly-summary/")
async def get_anomaly_summary(project_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Get summary of anomalies across observations"""
    query = db.query(models.DataPoint)
    
    if project_id:
        query = query.join(models.Observation).filter(
            models.Observation.project_id == project_id
        )
    
    total_points = query.count()
    anomalies = query.filter(models.DataPoint.is_anomaly == 1).count()
    
    return {
        "total_data_points": total_points,
        "total_anomalies": anomalies,
        "anomaly_rate": anomalies / total_points if total_points > 0 else 0
    }


# Statistics endpoints
@app.get("/stats/overview/")
async def get_stats_overview(db: Session = Depends(get_db)):
    """Get overall system statistics"""
    n_projects = db.query(models.Project).count()
    n_observations = db.query(models.Observation).count()
    n_data_points = db.query(models.DataPoint).count()
    n_anomalies = db.query(models.DataPoint).filter(models.DataPoint.is_anomaly == 1).count()
    
    return {
        "projects": n_projects,
        "observations": n_observations,
        "data_points": n_data_points,
        "anomalies": n_anomalies,
        "anomaly_rate": n_anomalies / n_data_points if n_data_points > 0 else 0
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

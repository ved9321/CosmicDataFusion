# COSMIC Data Fusion Platform 🌌

## Overview

COSMIC Data Fusion is a production-ready MVP platform that standardizes and harmonizes fragmented astronomical datasets. It provides a complete pipeline from data ingestion to visualization and anomaly detection.

## Features

### Core Capabilities
- **Data Ingestion Engine**: Ingest FITS and CSV files, query Gaia DR3 and SIMBAD
- **Standardization Pipeline**: Convert coordinates to ICRS (J2000), standardize units to SI
- **Unified Metadata Repository**: PostgreSQL database with SQLAlchemy ORM
- **Visualization Layer**: Interactive sky maps, light curves, and distributions using Plotly
- **ML Anomaly Detection**: Isolation Forest algorithm for detecting unusual observations

### Tech Stack
- **Backend**: FastAPI (Python)
- **Frontend**: Streamlit
- **Database**: PostgreSQL
- **Astronomy**: Astropy, Astroquery
- **ML**: scikit-learn
- **Containerization**: Docker & Docker Compose

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- At least 4GB RAM available
- Ports 8000, 8501, and 5432 available

### Installation

1. Clone or extract the project:
```bash
cd cosmic-data-fusion
```

2. Build and start all services:
```bash
docker-compose up --build
```

This will start:
- PostgreSQL database on `localhost:5432`
- FastAPI backend on `http://localhost:8000`
- Streamlit frontend on `http://localhost:8501`

3. Access the application:
- **Web Interface**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Base**: http://localhost:8000

### Alternative: Run Without Docker

If you prefer to run without Docker:

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start PostgreSQL (adjust connection string as needed):
```bash
# Make sure PostgreSQL is running
export DATABASE_URL="postgresql://cosmic_user:cosmic_pass@localhost:5432/cosmic_db"
```

3. Start the backend:
```bash
cd backend
python main.py
```

4. Start the frontend (in a new terminal):
```bash
streamlit run frontend/app.py
```

## Usage Guide

### 1. Create a Project     mee
- Navigate to the "Projects" page
- Click "Create Project" tab
- Fill in project details (name, description, PI)
- Submit

### 2. Ingest Data

#### Option A: Generate Mock Data
- Go to "Data Ingestion" page
- Select "Generate Mock Data" tab
- Choose project and number of objects
- Click "Generate Mock Data"

#### Option B: Upload Files
- Prepare your FITS or CSV file
- Go to "Data Ingestion" → "Upload File" tab
- Select project, choose file, add metadata
- Click "Upload and Ingest"

### 3. Query External Catalogs
- Navigate to "Query Catalogs" page
- Choose Gaia DR3 or SIMBAD
- Enter coordinates or object name
- View results and visualizations

### 4. Run Anomaly Detection
- Go to "Anomaly Detection" page
- Select an observation
- Click "Run Anomaly Detection"
- View detected anomalies and statistics

### 5. Visualize Data
- Navigate to "Visualization" page
- Select an observation
- Choose visualization type:
  - Sky Map (RA/Dec plot)
  - Anomaly Distribution
  - Magnitude Distribution
  - Data Table

## API Endpoints

### Projects
- `POST /projects/` - Create project
- `GET /projects/` - List projects
- `GET /projects/{id}` - Get project details
- `DELETE /projects/{id}` - Delete project

### Observations
- `GET /observations/` - List observations
- `GET /observations/{id}` - Get observation details

### Data Points
- `GET /data-points/` - List data points
- `GET /data-points/anomalies/` - Get anomalous points

### Ingestion
- `POST /ingest/mock-data/` - Generate mock data
- `POST /ingest/file/` - Upload and ingest file

### Harmonization
- `POST /harmonize/convert-coordinates/` - Convert coordinates to ICRS

### External Queries
- `POST /query/gaia/` - Query Gaia DR3
- `POST /query/simbad/` - Query SIMBAD

### Anomaly Detection
- `POST /ml/detect-anomalies/{observation_id}` - Detect anomalies
- `GET /ml/anomaly-summary/` - Get anomaly summary

### Statistics
- `GET /stats/overview/` - System statistics

Full API documentation available at: http://localhost:8000/docs

## Architecture

```
cosmic-data-fusion/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database configuration
│   ├── harmonizer.py        # AstroHarmonizer class
│   ├── ingestion.py         # Data ingestion engine
│   ├── ml_anomaly.py        # Anomaly detection
│   └── Dockerfile
├── frontend/
│   ├── app.py               # Streamlit application
│   └── Dockerfile
├── data/                    # Data directory (mounted volume)
├── docker-compose.yml
└── requirements.txt
```

## Data Standardization

### Coordinate System
- All coordinates converted to **ICRS (J2000)**
- Input systems supported: ICRS, FK5, FK4, Galactic
- Equinoxes supported: J2000, B1950

### Units Standardization
- **Distance**: Converted to meters (m)
- **Flux**: Converted to watts (W) or W/m²/Hz
- **Proper Motion**: milliarcseconds/year (mas/yr)
- **Radial Velocity**: meters/second (m/s)

## Database Schema

### Projects
- Research project metadata
- PI information
- Creation timestamps

### Observations
- Observation session details
- Telescope and instrument info
- Target information
- Coordinate system metadata

### DataPoints
- Standardized RA/Dec (ICRS)
- Original coordinates (for reference)
- Photometric data
- Distance measurements
- Proper motion and radial velocity
- Anomaly scores

## Machine Learning

The platform uses **Isolation Forest** for anomaly detection:
- Unsupervised learning algorithm
- Identifies unusual data points
- Configurable contamination rate (default: 10%)
- Features used:
  - Positional (RA, Dec)
  - Photometric (magnitude, flux)
  - Distance
  - Proper motion
  - Radial velocity

## Development

### Adding New Features

1. **Backend**: Add endpoints in `backend/main.py`
2. **Frontend**: Add pages/sections in `frontend/app.py`
3. **Database**: Modify models in `backend/models.py`

### Testing

```bash
# Test backend endpoints
curl http://localhost:8000/
curl http://localhost:8000/stats/overview/

# Access interactive API docs
# http://localhost:8000/docs
```

## Troubleshooting

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps

# View logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Port Conflicts
If ports are already in use, edit `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Change 8000 to 8001
  - "8502:8501"  # Change 8501 to 8502
```

### Clear Data and Restart
```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Rebuild and start
docker-compose up --build
```

## Future Enhancements

- [ ] Additional ML models (clustering, classification)
- [ ] More visualization types (3D plots, animations)
- [ ] Batch processing for large datasets
- [ ] Real-time data streaming
- [ ] User authentication and authorization
- [ ] Export to various formats (VOTable, HDF5)
- [ ] Integration with more astronomical catalogs
- [ ] Advanced query builder
- [ ] Collaborative features

## Contributing

This is an MVP project. Contributions welcome:
1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

## License

MIT License - feel free to use and modify for your research.

## Acknowledgments

- Built with Astropy and Astroquery
- Data from Gaia DR3 and SIMBAD catalogs
- Powered by FastAPI and Streamlit

## Contact

For questions or issues, please create an issue in the repository.

---

**COSMIC Data Fusion** - Bringing order to astronomical chaos 🌌✨

# COSMIC Data Fusion - Architecture Documentation

## System Overview

COSMIC Data Fusion is a microservices-based platform designed to standardize, harmonize, and analyze astronomical datasets from various sources.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         User Layer                           │
│                                                              │
│  ┌──────────────┐              ┌─────────────────────┐     │
│  │   Browser    │◄────────────►│  Streamlit Frontend │     │
│  │              │   Port 8501  │    (UI Layer)       │     │
│  └──────────────┘              └──────────┬──────────┘     │
│                                           │                  │
└───────────────────────────────────────────┼──────────────────┘
                                           │
                                           │ HTTP/REST
                                           │
┌───────────────────────────────────────────┼──────────────────┐
│                    Application Layer      ▼                  │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         FastAPI Backend (Port 8000)                │    │
│  │                                                     │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────┐│    │
│  │  │   REST API   │  │  Business    │  │   ML     ││    │
│  │  │  Endpoints   │  │   Logic      │  │ Models   ││    │
│  │  └──────────────┘  └──────────────┘  └──────────┘│    │
│  │                                                     │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │         Core Services                         │ │    │
│  │  │  • DataIngestionEngine                        │ │    │
│  │  │  • AstroHarmonizer                           │ │    │
│  │  │  • AnomalyDetector                           │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  └────────────────────────────────────────────────────┘    │
│                            │                                 │
└────────────────────────────┼─────────────────────────────────┘
                            │
                            │ SQLAlchemy ORM
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      Data Layer                              │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         PostgreSQL Database (Port 5432)            │    │
│  │                                                     │    │
│  │  ┌──────────┐  ┌─────────────┐  ┌────────────┐   │    │
│  │  │ Projects │  │ Observations │  │ DataPoints │   │    │
│  │  └──────────┘  └─────────────┘  └────────────┘   │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘

External Services:
  ┌──────────┐     ┌──────────┐
  │ Gaia DR3 │     │  SIMBAD  │
  └──────────┘     └──────────┘
       ▲                ▲
       └────────┬───────┘
                │ Astroquery
                │
        [Backend Service]
```

## Component Details

### 1. Frontend Layer (Streamlit)

**Purpose**: User interface for interacting with the platform

**Key Features**:
- Dashboard with system statistics
- Project management interface
- Data ingestion UI (file upload, mock data)
- External catalog query interface
- Anomaly detection controls
- Interactive visualizations

**Technology Stack**:
- Streamlit 1.28.1
- Plotly 5.18.0 (interactive plots)
- Matplotlib 3.8.2 (static plots)
- Pandas for data manipulation

**File**: `frontend/app.py`

### 2. Backend Layer (FastAPI)

**Purpose**: RESTful API service and business logic

**Key Components**:

#### a) REST API (`main.py`)
- 20+ endpoints for CRUD operations
- Authentication-ready structure
- CORS enabled for cross-origin requests
- Automatic OpenAPI documentation

**Endpoint Categories**:
- Projects: `/projects/*`
- Observations: `/observations/*`
- Data Points: `/data-points/*`
- Ingestion: `/ingest/*`
- Harmonization: `/harmonize/*`
- External Queries: `/query/*`
- ML Operations: `/ml/*`
- Statistics: `/stats/*`

#### b) Data Ingestion Engine (`ingestion.py`)
**Responsibilities**:
- FITS file parsing (using astropy.io.fits)
- CSV/TSV file parsing
- Gaia DR3 queries (via astroquery)
- SIMBAD queries (via astroquery)
- Mock data generation for testing
- Column name standardization
- Data preparation for database

**Key Methods**:
```python
- ingest_fits(filepath)
- ingest_csv(filepath, delimiter)
- query_gaia_dr3(ra, dec, radius, max_results)
- query_simbad(object_name, ra, dec, radius)
- generate_mock_fits_data(n_objects)
- prepare_for_database(df, project_id, metadata)
```

#### c) AstroHarmonizer (`harmonizer.py`)
**Responsibilities**:
- Coordinate system conversions
- Unit standardization to SI
- Magnitude to flux conversions

**Supported Transformations**:
- Coordinate systems: ICRS, FK5, FK4, Galactic
- Equinoxes: J2000, B1950
- Distance units: pc, kpc, Mpc, ly, au, km, m
- Flux units: Jy, mJy, μJy, erg/s/cm², W/m²

**Key Methods**:
```python
- convert_to_icrs(ra, dec, coord_system, equinox)
- distance_to_meters(distance, unit)
- flux_to_watts(flux, unit, frequency)
- magnitude_to_flux(magnitude, filter_band)
- harmonize_dataframe(df, ra_col, dec_col)
- parallax_to_distance(parallax_mas)
```

#### d) Anomaly Detector (`ml_anomaly.py`)
**Algorithm**: Isolation Forest (scikit-learn)

**Features Used**:
- Positional: RA, Dec
- Photometric: magnitude, magnitude_error, flux
- Distance: distance_meters, parallax
- Kinematic: proper motion (pm_ra, pm_dec), radial_velocity

**Configuration**:
- Contamination: 10% (configurable)
- N_estimators: 100
- Random state: 42 (reproducible)

**Key Methods**:
```python
- fit(df)
- predict(df)
- detect_anomalies(df)
- get_anomalies(df, threshold)
- save_model(filepath)
- load_model(filepath)
```

### 3. Data Layer (PostgreSQL)

**Purpose**: Persistent storage of astronomical data and metadata

**Database Schema**:

#### Projects Table
```sql
- id: INTEGER (PK)
- name: VARCHAR(255) UNIQUE
- description: TEXT
- pi_name: VARCHAR(255)
- created_at: TIMESTAMP
- updated_at: TIMESTAMP
```

#### Observations Table
```sql
- id: INTEGER (PK)
- project_id: INTEGER (FK)
- observation_date: TIMESTAMP
- telescope: VARCHAR(255)
- instrument: VARCHAR(255)
- filter_band: VARCHAR(50)
- exposure_time: FLOAT
- target_name: VARCHAR(255)
- object_type: VARCHAR(100)
- equinox: VARCHAR(20)
- coordinate_system: VARCHAR(20)
- seeing: FLOAT
- airmass: FLOAT
- source_file: VARCHAR(500)
- file_format: VARCHAR(20)
- metadata_json: JSON
- created_at: TIMESTAMP
```

#### DataPoints Table
```sql
- id: INTEGER (PK)
- observation_id: INTEGER (FK)
- ra_degrees: FLOAT (standardized)
- dec_degrees: FLOAT (standardized)
- original_ra: FLOAT
- original_dec: FLOAT
- original_coord_system: VARCHAR(20)
- flux_watts: FLOAT
- flux_error_watts: FLOAT
- magnitude: FLOAT
- magnitude_error: FLOAT
- distance_meters: FLOAT
- distance_error_meters: FLOAT
- parallax_arcsec: FLOAT
- radial_velocity_ms: FLOAT
- redshift: FLOAT
- pm_ra: FLOAT
- pm_dec: FLOAT
- mjd: FLOAT
- observation_timestamp: TIMESTAMP
- quality_flag: VARCHAR(50)
- anomaly_score: FLOAT
- is_anomaly: INTEGER (0 or 1)
- extra_data: JSON
- created_at: TIMESTAMP
```

**Relationships**:
- Project → Observations (1:N)
- Observation → DataPoints (1:N)
- Cascading deletes enabled

### 4. External Services

#### Gaia DR3
- Access via astroquery.gaia
- Cone search functionality
- Returns: positions, parallaxes, proper motions, photometry
- Rate limited by ESA

#### SIMBAD
- Access via astroquery.simbad
- Object name resolution
- Cone search functionality
- Returns: identifiers, object types, measurements
- Rate limited by CDS

## Data Flow

### 1. Data Ingestion Flow
```
User Upload → FastAPI Endpoint → DataIngestionEngine
                                        ↓
                              Parse File (FITS/CSV)
                                        ↓
                              Standardize Columns
                                        ↓
                                AstroHarmonizer
                                        ↓
                            Convert to ICRS + SI Units
                                        ↓
                              Create Observation
                                        ↓
                           Insert DataPoints (bulk)
                                        ↓
                                    Database
```

### 2. Anomaly Detection Flow
```
User Request → FastAPI Endpoint → Query DataPoints
                                        ↓
                              Convert to DataFrame
                                        ↓
                                AnomalyDetector
                                        ↓
                          Extract Features (9 dimensions)
                                        ↓
                            StandardScaler Transform
                                        ↓
                        Isolation Forest Prediction
                                        ↓
                            Update Anomaly Scores
                                        ↓
                              Return Summary
```

### 3. External Query Flow
```
User Input (RA/Dec/Name) → FastAPI Endpoint
                                 ↓
                         DataIngestionEngine
                                 ↓
                    Astroquery (Gaia/SIMBAD)
                                 ↓
                          Parse Results
                                 ↓
                      Standardize Format
                                 ↓
                    Return to Frontend (JSON)
                                 ↓
                      Display + Visualize
```

## Deployment Architecture

### Docker Compose Services

```yaml
services:
  postgres:    # Database
    - Image: postgres:15-alpine
    - Port: 5432
    - Volume: postgres_data
    
  backend:     # FastAPI
    - Build: ./backend/Dockerfile
    - Port: 8000
    - Depends: postgres
    
  frontend:    # Streamlit
    - Build: ./frontend/Dockerfile
    - Port: 8501
    - Depends: backend
```

### Service Dependencies
```
Frontend → Backend → Database
   ↓
External
Catalogs
```

## Scalability Considerations

### Current Design (MVP)
- Single instance of each service
- Direct database connections
- Synchronous processing

### Future Enhancements
- **Horizontal Scaling**: Multiple backend instances behind load balancer
- **Queue System**: Celery/RabbitMQ for async processing
- **Caching**: Redis for frequently accessed data
- **CDN**: Static asset delivery
- **Database**: Read replicas for query load
- **Object Storage**: S3/MinIO for large FITS files

## Security

### Current Implementation
- CORS enabled (development mode)
- No authentication (MVP)
- Environment variables for secrets

### Production Recommendations
- JWT authentication
- Role-based access control (RBAC)
- API rate limiting
- Input validation (Pydantic)
- SQL injection prevention (SQLAlchemy ORM)
- HTTPS/TLS
- Secrets management (Vault, AWS Secrets Manager)

## Performance

### Optimization Strategies
1. **Database**:
   - Indexes on: ra_degrees, dec_degrees, observation_date
   - Bulk inserts for data points
   - Connection pooling (10 connections, 20 overflow)

2. **API**:
   - Pagination on list endpoints
   - Lazy loading of relationships
   - Query result limits

3. **ML**:
   - Batch processing for anomaly detection
   - Model persistence (pickle)
   - Feature caching

## Monitoring & Logging

### Current Status
- Console logging for all services
- Docker logs available via `docker-compose logs`

### Recommended Additions
- Structured logging (JSON)
- Centralized logging (ELK stack)
- Application metrics (Prometheus)
- Dashboards (Grafana)
- Error tracking (Sentry)
- Performance monitoring (APM)

## Testing Strategy

### Current Tests
- `test_api.py`: End-to-end API tests
- Manual testing via Streamlit UI
- OpenAPI docs for interactive testing

### Recommended Tests
- Unit tests (pytest)
- Integration tests
- Load tests (Locust)
- Security tests (OWASP)

## Technology Decisions

### Why FastAPI?
- High performance (async)
- Automatic OpenAPI docs
- Modern Python features
- Easy validation (Pydantic)

### Why Streamlit?
- Rapid prototyping
- Built-in widgets
- Python-native (no HTML/CSS/JS)
- Easy deployment

### Why PostgreSQL?
- JSONB support (flexible metadata)
- Strong ACID guarantees
- Excellent spatial extensions (PostGIS potential)
- Proven reliability

### Why Astropy?
- De facto standard for astronomy in Python
- Comprehensive coordinate transformations
- FITS file support
- Unit-aware calculations

### Why Isolation Forest?
- Unsupervised (no labels needed)
- Effective for high-dimensional data
- Fast training and prediction
- Robust to outliers

## File Structure
```
cosmic-data-fusion/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI app & routes
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # DB connection & session
│   ├── harmonizer.py        # Coordinate/unit conversion
│   ├── ingestion.py         # Data loading & parsing
│   ├── ml_anomaly.py        # Isolation Forest
│   └── Dockerfile
├── frontend/
│   ├── app.py               # Streamlit UI
│   └── Dockerfile
├── scripts/
│   └── generate_sample_data.py
├── data/                    # Volume mount
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── ARCHITECTURE.md          # This file
├── start.sh
└── test_api.py
```

## API Documentation

Full interactive API docs available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## Maintenance

### Regular Tasks
- Database backups
- Log rotation
- Dependency updates
- Security patches

### Backup Strategy
```bash
# Database backup
docker-compose exec postgres pg_dump -U cosmic_user cosmic_db > backup.sql

# Restore
docker-compose exec -T postgres psql -U cosmic_user cosmic_db < backup.sql
```

## Contributing

See README.md for contribution guidelines.

## License

MIT License

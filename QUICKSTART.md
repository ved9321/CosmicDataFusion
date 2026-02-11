# COSMIC Data Fusion - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Start the Services
```bash
cd cosmic-data-fusion
docker-compose up --build
```

Or use the convenience script:
```bash
./start.sh
```

**Wait 30-60 seconds** for all services to initialize.

### Step 2: Access the Application
Open your browser and navigate to:
- **Web Interface**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

### Step 3: Try It Out!

#### Option A: Use the Web Interface (Recommended)
1. Go to http://localhost:8501
2. Click "Projects" in the sidebar
3. Create a new project
4. Go to "Data Ingestion"
5. Generate mock data or upload a file
6. Explore visualizations and run anomaly detection

#### Option B: Use the API
```bash
# Test the API
python test_api.py

# Or manually with curl:
# Create a project
curl -X POST http://localhost:8000/projects/ \
  -H "Content-Type: application/json" \
  -d '{"name": "My First Project", "description": "Test project"}'

# Generate mock data (replace project_id=1 with your project ID)
curl -X POST "http://localhost:8000/ingest/mock-data/?project_id=1&n_objects=100"
```

## 📊 What Can You Do?

### 1. Manage Projects
- Create astronomical research projects
- Track observations and data points
- Organize your data by project

### 2. Ingest Data
- Upload FITS files
- Upload CSV/TSV files
- Generate mock data for testing
- Query Gaia DR3 catalog
- Query SIMBAD catalog

### 3. Standardize Data
All data is automatically:
- Converted to ICRS (J2000) coordinates
- Standardized to SI units (meters, watts)
- Validated and cleaned

### 4. Detect Anomalies
- Run ML-based anomaly detection
- Uses Isolation Forest algorithm
- Identifies unusual observations
- View anomaly scores and statistics

### 5. Visualize
- Interactive sky maps
- Magnitude distributions
- Anomaly score distributions
- Data tables with export

## 🎯 Example Workflows

### Workflow 1: Analyze a FITS Catalog
1. Create a project: "Stellar Survey"
2. Upload your FITS file with stellar data
3. View the data in the Visualization page
4. Run anomaly detection to find unusual stars
5. Export the results

### Workflow 2: Query External Catalogs
1. Go to "Query Catalogs"
2. Enter coordinates (e.g., RA=83.63, Dec=22.01 for Orion)
3. Query Gaia DR3 for nearby objects
4. View the results on an interactive sky map
5. Save interesting objects to a project

### Workflow 3: Time Series Analysis
1. Generate mock time series data
2. View the light curve
3. Detect anomalous measurements
4. Identify potential variable stars

## 🔧 Common Commands

### Check Service Status
```bash
docker-compose ps
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Reset Everything (Delete all data)
```bash
docker-compose down -v
docker-compose up --build
```

## 🐛 Troubleshooting

### Problem: Services won't start
**Solution**: Check if ports are available
```bash
# Check if ports 8000, 8501, 5432 are in use
lsof -i :8000
lsof -i :8501
lsof -i :5432

# If they're in use, edit docker-compose.yml to use different ports
```

### Problem: Can't connect to backend
**Solution**: Wait longer, check logs
```bash
docker-compose logs backend
```

### Problem: Database connection errors
**Solution**: Restart the database
```bash
docker-compose restart postgres
```

### Problem: "Permission denied" errors
**Solution**: Make scripts executable
```bash
chmod +x start.sh test_api.py scripts/generate_sample_data.py
```

## 📚 Next Steps

After getting started:
1. Read the full README.md for detailed documentation
2. Check ARCHITECTURE.md to understand the system design
3. Explore the API docs at http://localhost:8000/docs
4. Generate sample data: `python scripts/generate_sample_data.py`
5. Upload your own astronomical data

## 💡 Tips

- **Mock Data**: Perfect for testing without real files
- **API Documentation**: Interactive - you can try endpoints directly
- **Anomaly Detection**: Works best with 50+ data points
- **Gaia Queries**: Limited to ~10 queries per minute
- **File Formats**: FITS files should have a BinTable extension

## 🆘 Need Help?

1. Check the logs: `docker-compose logs`
2. Try the test suite: `python test_api.py`
3. Restart everything: `docker-compose restart`
4. Read the README.md for more details
5. Check ARCHITECTURE.md for system design

## 🌟 Features Summary

✅ **Data Ingestion**: FITS, CSV, Gaia, SIMBAD  
✅ **Standardization**: ICRS coordinates, SI units  
✅ **Database**: PostgreSQL with full metadata  
✅ **ML**: Anomaly detection with Isolation Forest  
✅ **Visualization**: Interactive plots with Plotly  
✅ **API**: RESTful with automatic documentation  
✅ **UI**: User-friendly Streamlit interface  

---

**Happy exploring! 🌌**

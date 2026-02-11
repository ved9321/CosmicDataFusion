#!/usr/bin/env python3
"""
Test script for COSMIC Data Fusion API
Run this after starting the services to verify everything works
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_health_check():
    """Test basic health check"""
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200
    print("✅ Health check passed!")

def test_create_project():
    """Test project creation"""
    print_section("2. Create Project")
    data = {
        "name": f"Test Project {datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "description": "Automated test project for COSMIC Data Fusion",
        "pi_name": "Dr. Test User"
    }
    response = requests.post(f"{BASE_URL}/projects/", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    assert response.status_code == 200
    print(f"✅ Project created with ID: {result['id']}")
    return result['id']

def test_list_projects():
    """Test listing projects"""
    print_section("3. List Projects")
    response = requests.get(f"{BASE_URL}/projects/")
    print(f"Status: {response.status_code}")
    projects = response.json()
    print(f"Found {len(projects)} projects")
    if projects:
        print(f"Latest project: {projects[-1]['name']}")
    assert response.status_code == 200
    print("✅ Projects listed successfully!")

def test_ingest_mock_data(project_id):
    """Test mock data ingestion"""
    print_section("4. Ingest Mock Data")
    params = {
        "project_id": project_id,
        "n_objects": 100
    }
    response = requests.post(f"{BASE_URL}/ingest/mock-data/", params=params)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    assert response.status_code == 200
    print(f"✅ Mock data ingested! Observation ID: {result['observation_id']}")
    return result['observation_id']

def test_list_observations():
    """Test listing observations"""
    print_section("5. List Observations")
    response = requests.get(f"{BASE_URL}/observations/")
    print(f"Status: {response.status_code}")
    observations = response.json()
    print(f"Found {len(observations)} observations")
    assert response.status_code == 200
    print("✅ Observations listed successfully!")

def test_list_data_points(observation_id):
    """Test listing data points"""
    print_section("6. List Data Points")
    params = {"observation_id": observation_id, "limit": 10}
    response = requests.get(f"{BASE_URL}/data-points/", params=params)
    print(f"Status: {response.status_code}")
    data_points = response.json()
    print(f"Found {len(data_points)} data points (showing first 10)")
    if data_points:
        print(f"Sample data point: RA={data_points[0]['ra_degrees']:.4f}°, "
              f"Dec={data_points[0]['dec_degrees']:.4f}°")
    assert response.status_code == 200
    print("✅ Data points retrieved successfully!")

def test_coordinate_conversion():
    """Test coordinate conversion"""
    print_section("7. Coordinate Conversion")
    data = {
        "ra": 83.6333,
        "dec": 22.0145,
        "coord_system": "icrs",
        "equinox": "J2000"
    }
    response = requests.post(f"{BASE_URL}/harmonize/convert-coordinates/", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Original: RA={result['original']['ra']}°, Dec={result['original']['dec']}°")
    print(f"ICRS: RA={result['icrs']['ra']:.6f}°, Dec={result['icrs']['dec']:.6f}°")
    assert response.status_code == 200
    print("✅ Coordinate conversion successful!")

def test_anomaly_detection(observation_id):
    """Test anomaly detection"""
    print_section("8. Anomaly Detection")
    response = requests.post(f"{BASE_URL}/ml/detect-anomalies/{observation_id}")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    assert response.status_code == 200
    summary = result['summary']
    print(f"✅ Anomaly detection complete!")
    print(f"   Total points: {summary['total_points']}")
    print(f"   Anomalies found: {summary['n_anomalies']}")
    print(f"   Anomaly rate: {summary['anomaly_rate']:.2%}")

def test_get_statistics():
    """Test statistics endpoint"""
    print_section("9. System Statistics")
    response = requests.get(f"{BASE_URL}/stats/overview/")
    print(f"Status: {response.status_code}")
    stats = response.json()
    print(f"Projects: {stats['projects']}")
    print(f"Observations: {stats['observations']}")
    print(f"Data Points: {stats['data_points']}")
    print(f"Anomalies: {stats['anomalies']} ({stats['anomaly_rate']:.2%})")
    assert response.status_code == 200
    print("✅ Statistics retrieved successfully!")

def run_all_tests():
    """Run all tests"""
    print("\n🌌 COSMIC Data Fusion - API Test Suite")
    print("=" * 60)
    
    try:
        # Wait for services
        print("\n⏳ Waiting for services to be ready...")
        max_attempts = 30
        for i in range(max_attempts):
            try:
                requests.get(f"{BASE_URL}/", timeout=2)
                break
            except:
                if i == max_attempts - 1:
                    print("❌ Services failed to start!")
                    return
                time.sleep(2)
        
        # Run tests
        test_health_check()
        project_id = test_create_project()
        test_list_projects()
        observation_id = test_ingest_mock_data(project_id)
        test_list_observations()
        test_list_data_points(observation_id)
        test_coordinate_conversion()
        test_anomaly_detection(observation_id)
        test_get_statistics()
        
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)
        print("\nThe COSMIC Data Fusion platform is working correctly!")
        print("\nNext steps:")
        print("  1. Open http://localhost:8501 in your browser")
        print("  2. Explore the web interface")
        print("  3. Try uploading your own astronomical data")
        print("  4. Check out the API docs at http://localhost:8000/docs")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  1. Make sure all services are running: docker-compose ps")
        print("  2. Check logs: docker-compose logs")
        print("  3. Restart services: docker-compose restart")

if __name__ == "__main__":
    run_all_tests()

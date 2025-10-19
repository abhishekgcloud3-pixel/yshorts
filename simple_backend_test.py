import requests
import sys
import time

def test_basic_endpoints():
    base_url = "https://clipify-17.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    print("🧪 Testing Basic Backend Endpoints")
    print("=" * 50)
    
    # Test 1: API Root
    try:
        response = requests.get(f"{api_url}/", timeout=10)
        if response.status_code == 200:
            print("✅ API Root - PASSED")
        else:
            print(f"❌ API Root - FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ API Root - FAILED ({str(e)})")
    
    # Test 2: Get All Jobs
    try:
        response = requests.get(f"{api_url}/jobs", timeout=10)
        if response.status_code == 200:
            jobs = response.json()
            print(f"✅ Get All Jobs - PASSED ({len(jobs)} jobs found)")
        else:
            print(f"❌ Get All Jobs - FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Get All Jobs - FAILED ({str(e)})")
    
    # Test 3: Create Job with Invalid URL
    try:
        response = requests.post(
            f"{api_url}/jobs",
            json={"youtube_url": "invalid-url"},
            timeout=10
        )
        if response.status_code in [200, 201]:
            data = response.json()
            print(f"✅ Create Job (Invalid URL) - PASSED (Job ID: {data.get('id', 'N/A')})")
        else:
            print(f"❌ Create Job (Invalid URL) - FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Create Job (Invalid URL) - FAILED ({str(e)})")
    
    # Test 4: Get Non-existent Job
    try:
        response = requests.get(f"{api_url}/jobs/fake-job-id", timeout=10)
        if response.status_code == 404:
            print("✅ Get Non-existent Job - PASSED")
        else:
            print(f"❌ Get Non-existent Job - FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Get Non-existent Job - FAILED ({str(e)})")
    
    print("\n🎯 Basic backend API tests completed!")

if __name__ == "__main__":
    test_basic_endpoints()
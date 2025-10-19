import requests
import sys
import time
import json
from datetime import datetime

class YouTubeShortsAPITester:
    def __init__(self, base_url="https://clipify-17.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def test_api_root(self):
        """Test API root endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f", Response: {data}"
            self.log_test("API Root Endpoint", success, details)
            return success
        except Exception as e:
            self.log_test("API Root Endpoint", False, str(e))
            return False

    def test_create_job_invalid_url(self):
        """Test job creation with invalid URL"""
        try:
            response = requests.post(
                f"{self.api_url}/jobs",
                json={"youtube_url": "invalid-url"},
                timeout=10
            )
            # Should either accept and fail later, or reject immediately
            success = response.status_code in [200, 201, 400, 422]
            details = f"Status: {response.status_code}"
            if response.status_code in [200, 201]:
                data = response.json()
                details += f", Job ID: {data.get('id', 'N/A')}"
            self.log_test("Create Job - Invalid URL", success, details)
            return success, None
        except Exception as e:
            self.log_test("Create Job - Invalid URL", False, str(e))
            return False, None

    def test_create_job_valid_url(self):
        """Test job creation with valid YouTube URL"""
        # Using a short, simple YouTube video for testing
        test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Rick Roll - short and well-known
        
        try:
            response = requests.post(
                f"{self.api_url}/jobs",
                json={"youtube_url": test_url},
                timeout=15
            )
            success = response.status_code in [200, 201]
            
            if success:
                data = response.json()
                job_id = data.get('id')
                details = f"Status: {response.status_code}, Job ID: {job_id}, Status: {data.get('status')}"
                self.log_test("Create Job - Valid URL", success, details)
                return success, job_id
            else:
                details = f"Status: {response.status_code}, Response: {response.text[:200]}"
                self.log_test("Create Job - Valid URL", success, details)
                return success, None
                
        except Exception as e:
            self.log_test("Create Job - Valid URL", False, str(e))
            return False, None

    def test_get_job_status(self, job_id):
        """Test getting job status"""
        if not job_id:
            self.log_test("Get Job Status", False, "No job ID provided")
            return False, None
            
        try:
            response = requests.get(f"{self.api_url}/jobs/{job_id}", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                details = f"Status: {response.status_code}, Job Status: {data.get('status')}, Progress: {data.get('progress', 'N/A')}"
                self.log_test("Get Job Status", success, details)
                return success, data
            else:
                details = f"Status: {response.status_code}"
                self.log_test("Get Job Status", success, details)
                return success, None
                
        except Exception as e:
            self.log_test("Get Job Status", False, str(e))
            return False, None

    def test_get_job_nonexistent(self):
        """Test getting non-existent job"""
        fake_id = "non-existent-job-id"
        try:
            response = requests.get(f"{self.api_url}/jobs/{fake_id}", timeout=10)
            success = response.status_code == 404
            details = f"Status: {response.status_code}"
            self.log_test("Get Non-existent Job", success, details)
            return success
        except Exception as e:
            self.log_test("Get Non-existent Job", False, str(e))
            return False

    def test_get_all_jobs(self):
        """Test getting all jobs"""
        try:
            response = requests.get(f"{self.api_url}/jobs", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                job_count = len(data) if isinstance(data, list) else 0
                details = f"Status: {response.status_code}, Jobs found: {job_count}"
                self.log_test("Get All Jobs", success, details)
                return success, data
            else:
                details = f"Status: {response.status_code}"
                self.log_test("Get All Jobs", success, details)
                return success, None
                
        except Exception as e:
            self.log_test("Get All Jobs", False, str(e))
            return False, None

    def monitor_job_processing(self, job_id, max_wait_time=300):
        """Monitor job processing until completion or timeout"""
        if not job_id:
            return False, None
            
        print(f"\n🔄 Monitoring job {job_id} processing...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            success, job_data = self.test_get_job_status(job_id)
            
            if not success or not job_data:
                return False, None
                
            status = job_data.get('status')
            progress = job_data.get('progress', '')
            
            print(f"   Status: {status}, Progress: {progress}")
            
            if status == 'completed':
                shorts_count = len(job_data.get('shorts', []))
                print(f"✅ Job completed! Generated {shorts_count} shorts")
                return True, job_data
            elif status == 'failed':
                error_msg = job_data.get('error_message', 'Unknown error')
                print(f"❌ Job failed: {error_msg}")
                return False, job_data
            elif status in ['pending', 'processing']:
                time.sleep(5)  # Wait 5 seconds before next check
            else:
                print(f"⚠️  Unknown status: {status}")
                time.sleep(5)
                
        print(f"⏰ Timeout after {max_wait_time} seconds")
        return False, None

    def test_shorts_accessibility(self, job_data):
        """Test if generated shorts are accessible"""
        if not job_data or 'shorts' not in job_data:
            self.log_test("Shorts Accessibility", False, "No shorts data provided")
            return False
            
        shorts = job_data['shorts']
        if not shorts:
            self.log_test("Shorts Accessibility", False, "No shorts generated")
            return False
            
        accessible_count = 0
        total_shorts = len(shorts)
        
        for i, short in enumerate(shorts):
            video_url = short.get('video_url', '')
            if video_url:
                full_url = f"{self.base_url}{video_url}"
                try:
                    response = requests.head(full_url, timeout=10)
                    if response.status_code == 200:
                        accessible_count += 1
                        print(f"   ✅ Short {i+1}: Accessible ({short.get('duration', 0):.1f}s)")
                    else:
                        print(f"   ❌ Short {i+1}: Not accessible (Status: {response.status_code})")
                except Exception as e:
                    print(f"   ❌ Short {i+1}: Error accessing - {str(e)}")
            else:
                print(f"   ❌ Short {i+1}: No video URL")
        
        success = accessible_count == total_shorts
        details = f"{accessible_count}/{total_shorts} shorts accessible"
        self.log_test("Shorts Accessibility", success, details)
        return success

    def validate_shorts_requirements(self, job_data):
        """Validate that shorts meet the requirements (5-7 shorts, 20-30 seconds each)"""
        if not job_data or 'shorts' not in job_data:
            self.log_test("Shorts Requirements", False, "No shorts data")
            return False
            
        shorts = job_data['shorts']
        shorts_count = len(shorts)
        
        # Check count (5-7 shorts)
        count_valid = 5 <= shorts_count <= 7
        
        # Check duration (20-30 seconds each)
        duration_valid_count = 0
        for short in shorts:
            duration = short.get('duration', 0)
            if 20 <= duration <= 30:
                duration_valid_count += 1
        
        duration_all_valid = duration_valid_count == shorts_count
        
        success = count_valid and duration_all_valid
        details = f"Count: {shorts_count}/5-7, Duration valid: {duration_valid_count}/{shorts_count}"
        
        self.log_test("Shorts Requirements", success, details)
        return success

    def run_comprehensive_test(self):
        """Run all tests in sequence"""
        print("🚀 Starting YouTube Shorts Creator API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Basic API tests
        self.test_api_root()
        self.test_get_all_jobs()
        self.test_get_job_nonexistent()
        self.test_create_job_invalid_url()
        
        # Main workflow test
        print("\n🎬 Testing main workflow with real YouTube video...")
        success, job_id = self.test_create_job_valid_url()
        
        if success and job_id:
            # Monitor processing
            processing_success, final_job_data = self.monitor_job_processing(job_id)
            
            if processing_success and final_job_data:
                # Test shorts accessibility and requirements
                self.test_shorts_accessibility(final_job_data)
                self.validate_shorts_requirements(final_job_data)
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print("⚠️  Some tests failed. Check details above.")
            return 1

def main():
    tester = YouTubeShortsAPITester()
    return tester.run_comprehensive_test()

if __name__ == "__main__":
    sys.exit(main())
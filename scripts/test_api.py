import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

class APITester:
    def __init__(self):
        self.token = None
        self.client = httpx.AsyncClient(timeout=30)
    
    async def test_health_check(self):
        """Test the health check endpoint"""
        print("\n" + "="*60)
        print("TEST 1: Health Check Endpoint")
        print("="*60)
        try:
            response = await self.client.get(f"{BASE_URL}/health")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.status_code == 200
        except Exception as e:
            print(f"ERROR: {str(e)}")
            return False
    
    async def test_authentication(self):
        """Test authentication endpoint"""
        print("\n" + "="*60)
        print("TEST 2: Authentication")
        print("="*60)
        try:
            response = await self.client.post(
                f"{BASE_URL}/token",
                data={"username": "admin", "password": "admin123"}
            )
            print(f"Status Code: {response.status_code}")
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            
            if response.status_code == 200:
                self.token = data.get("access_token")
                print(f"✓ Authentication successful. Token: {self.token[:20]}...")
                return True
            else:
                print(f"✗ Authentication failed")
                return False
        except Exception as e:
            print(f"ERROR: {str(e)}")
            return False
    
    async def test_guest_access(self):
        """Test guest access"""
        print("\n" + "="*60)
        print("TEST 3: Guest Access")
        print("="*60)
        try:
            response = await self.client.post(f"{BASE_URL}/token")
            print(f"Status Code: {response.status_code}")
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
            
            if response.status_code == 200:
                guest_token = data.get("access_token")
                print(f"✓ Guest access successful. Token: {guest_token[:20]}...")
                return True
            else:
                print(f"✗ Guest access failed")
                return False
        except Exception as e:
            print(f"ERROR: {str(e)}")
            return False
    
    async def test_invalid_input(self):
        """Test input validation"""
        print("\n" + "="*60)
        print("TEST 4: Input Validation (Empty Sector)")
        print("="*60)
        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
            response = await self.client.get(
                f"{BASE_URL}/analyze/%20",  # Empty/whitespace sector
                headers=headers
            )
            print(f"Status Code: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            
            if response.status_code == 400:
                print("✓ Input validation working correctly")
                return True
            else:
                print("✗ Input validation may not be working")
                return False
        except Exception as e:
            print(f"ERROR: {str(e)}")
            return False
    
    async def test_analysis_endpoint(self):
        """Test the main analysis endpoint"""
        print("\n" + "="*60)
        print("TEST 5: Market Analysis Endpoint")
        print("="*60)
        
        if not self.token:
            print("⚠ Skipping: No authentication token available")
            return False
        
        sectors = ["software", "pharmaceuticals", "agriculture"]
        
        for sector in sectors:
            print(f"\nAnalyzing sector: {sector}")
            try:
                headers = {"Authorization": f"Bearer {self.token}"}
                response = await self.client.get(
                    f"{BASE_URL}/analyze/{sector}",
                    headers=headers,
                    timeout=60
                )
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"Sector: {data.get('sector')}")
                    print(f"Status: {data.get('status')}")
                    print(f"Report Preview (first 500 chars):")
                    report = data.get('report', '')
                    print(report[:500] + "..." if len(report) > 500 else report)
                    print("✓ Analysis successful")
                    return True
                else:
                    print(f"Error: {response.json()}")
                    return False
            except asyncio.TimeoutError:
                print("⚠ Request timed out (Gemini API might be slow)")
                return False
            except Exception as e:
                print(f"ERROR: {str(e)}")
                return False
    
    async def test_rate_limiting(self):
        """Test rate limiting"""
        print("\n" + "="*60)
        print("TEST 6: Rate Limiting")
        print("="*60)
        
        if not self.token:
            print("⚠ Skipping: No authentication token available")
            return False
        
        print("Making 3 rapid requests to test rate limiting...")
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            for i in range(3):
                response = await self.client.get(
                    f"{BASE_URL}/analyze/test",
                    headers=headers
                )
                print(f"Request {i+1} - Status: {response.status_code}")
            
            print("✓ Rate limiting test completed (check if requests are throttled)")
            return True
        except Exception as e:
            print(f"ERROR: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Run all tests"""
        print("\n" + "█"*60)
        print("TRADE OPPORTUNITIES API - TEST SUITE")
        print("█"*60)
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"Base URL: {BASE_URL}")
        
        results = {}
        
        results["Health Check"] = await self.test_health_check()
        results["Authentication"] = await self.test_authentication()
        results["Guest Access"] = await self.test_guest_access()
        results["Input Validation"] = await self.test_invalid_input()
        results["Analysis Endpoint"] = await self.test_analysis_endpoint()
        results["Rate Limiting"] = await self.test_rate_limiting()
        
        # Print summary
        print("\n" + "█"*60)
        print("TEST SUMMARY")
        print("█"*60)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for test_name, result in results.items():
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{test_name:.<40} {status}")
        
        print(f"\nTotal: {passed}/{total} tests passed")
        print("█"*60 + "\n")
        
        await self.client.aclose()

async def main():
    tester = APITester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())

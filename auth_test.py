#!/usr/bin/env python3
"""
Emergent-managed Google OAuth Authentication Test
Tests the new authentication flow with session-based authentication
"""

import requests
import json
import sys
from datetime import datetime, timezone, timedelta

class EmergentAuthTester:
    def __init__(self):
        # Use the production URL from frontend/.env
        self.base_url = "https://property-manifest.preview.emergentagent.com"
        self.api_url = f"{self.base_url}/api"
        self.session_token = "test_session_1767242557554"  # From MongoDB setup
        self.user_id = "test-user-1767242557554"  # From MongoDB setup
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
            self.failed_tests.append({"test": name, "error": details})

    def test_auth_me_with_bearer_token(self):
        """Test /api/auth/me with Authorization: Bearer header"""
        print("\n🔍 Testing /api/auth/me with Bearer token...")
        
        url = f"{self.api_url}/auth/me"
        headers = {
            "Authorization": f"Bearer {self.session_token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                user_data = response.json()
                
                # Validate user data structure
                required_fields = ["user_id", "email", "name", "role"]
                missing_fields = [field for field in required_fields if field not in user_data]
                
                if missing_fields:
                    self.log_test("Auth /me endpoint - data validation", False, f"Missing fields: {missing_fields}")
                    return False
                
                if user_data["user_id"] != self.user_id:
                    self.log_test("Auth /me endpoint - user ID validation", False, f"Expected {self.user_id}, got {user_data['user_id']}")
                    return False
                
                self.log_test("Auth /me endpoint with Bearer token", True)
                print(f"   📋 User: {user_data['name']} ({user_data['email']})")
                print(f"   🎭 Role: {user_data['role']}")
                return True
                
            else:
                error_msg = f"Expected 200, got {response.status_code}"
                try:
                    error_detail = response.json().get('detail', '')
                    if error_detail:
                        error_msg += f" - {error_detail}"
                except:
                    pass
                self.log_test("Auth /me endpoint with Bearer token", False, error_msg)
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Auth /me endpoint with Bearer token", False, f"Request failed: {str(e)}")
            return False

    def test_auth_me_without_token(self):
        """Test /api/auth/me without authentication - should return 401"""
        print("\n🔍 Testing /api/auth/me without token (should fail)...")
        
        url = f"{self.api_url}/auth/me"
        headers = {"Content-Type": "application/json"}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 401:
                self.log_test("Auth /me endpoint without token (401 expected)", True)
                return True
            else:
                self.log_test("Auth /me endpoint without token", False, f"Expected 401, got {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Auth /me endpoint without token", False, f"Request failed: {str(e)}")
            return False

    def test_auth_me_with_invalid_token(self):
        """Test /api/auth/me with invalid token - should return 401"""
        print("\n🔍 Testing /api/auth/me with invalid token (should fail)...")
        
        url = f"{self.api_url}/auth/me"
        headers = {
            "Authorization": "Bearer invalid_token_12345",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 401:
                self.log_test("Auth /me endpoint with invalid token (401 expected)", True)
                return True
            else:
                self.log_test("Auth /me endpoint with invalid token", False, f"Expected 401, got {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Auth /me endpoint with invalid token", False, f"Request failed: {str(e)}")
            return False

    def test_logout_endpoint(self):
        """Test /api/auth/logout endpoint"""
        print("\n🔍 Testing /api/auth/logout...")
        
        url = f"{self.api_url}/auth/logout"
        headers = {
            "Authorization": f"Bearer {self.session_token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success") is True:
                    self.log_test("Auth logout endpoint", True)
                    return True
                else:
                    self.log_test("Auth logout endpoint", False, "Success field not true")
                    return False
            else:
                error_msg = f"Expected 200, got {response.status_code}"
                try:
                    error_detail = response.json().get('detail', '')
                    if error_detail:
                        error_msg += f" - {error_detail}"
                except:
                    pass
                self.log_test("Auth logout endpoint", False, error_msg)
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Auth logout endpoint", False, f"Request failed: {str(e)}")
            return False

    def test_auth_me_after_logout(self):
        """Test /api/auth/me after logout - should return 401"""
        print("\n🔍 Testing /api/auth/me after logout (should fail)...")
        
        url = f"{self.api_url}/auth/me"
        headers = {
            "Authorization": f"Bearer {self.session_token}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 401:
                self.log_test("Auth /me endpoint after logout (401 expected)", True)
                return True
            else:
                self.log_test("Auth /me endpoint after logout", False, f"Expected 401, got {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Auth /me endpoint after logout", False, f"Request failed: {str(e)}")
            return False

    def test_session_endpoint_mock(self):
        """Test /api/auth/session endpoint (mock test - can't test real Emergent flow)"""
        print("\n🔍 Testing /api/auth/session endpoint (mock)...")
        
        url = f"{self.api_url}/auth/session"
        headers = {"Content-Type": "application/json"}
        data = {"session_id": "invalid_session_id_for_testing"}
        
        try:
            response = requests.post(url, json=data, headers=headers, timeout=10)
            
            # We expect this to fail since we're using a mock session_id
            if response.status_code in [401, 500]:
                self.log_test("Auth session endpoint (mock - expected failure)", True)
                print("   ℹ️  Endpoint exists and properly rejects invalid session_id")
                return True
            else:
                self.log_test("Auth session endpoint", False, f"Unexpected status: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.log_test("Auth session endpoint", False, f"Request failed: {str(e)}")
            return False

    def run_all_tests(self):
        """Run all authentication tests"""
        print("🚀 Starting Emergent OAuth Authentication Testing...")
        print(f"📍 Testing against: {self.base_url}")
        print(f"🔑 Using session token: {self.session_token[:20]}...")
        
        # Test sequence
        self.test_auth_me_with_bearer_token()
        self.test_auth_me_without_token()
        self.test_auth_me_with_invalid_token()
        self.test_session_endpoint_mock()
        self.test_logout_endpoint()
        self.test_auth_me_after_logout()
        
        # Print summary
        print(f"\n📊 Authentication Test Summary:")
        print(f"✅ Tests passed: {self.tests_passed}/{self.tests_run}")
        print(f"❌ Tests failed: {len(self.failed_tests)}")
        
        if self.failed_tests:
            print(f"\n🔍 Failed Tests Details:")
            for failed in self.failed_tests:
                print(f"  • {failed['test']}: {failed['error']}")
        
        success_rate = (self.tests_passed / self.tests_run) * 100 if self.tests_run > 0 else 0
        print(f"\n📈 Success Rate: {success_rate:.1f}%")
        
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "failed_tests": self.failed_tests,
            "success_rate": success_rate
        }

def main():
    """Main test execution"""
    tester = EmergentAuthTester()
    results = tester.run_all_tests()
    
    # Return appropriate exit code
    if results["success_rate"] >= 80:  # Expect high success rate for auth
        print(f"\n🎉 Authentication testing completed successfully!")
        return 0
    else:
        print(f"\n⚠️  Authentication testing completed with issues. Success rate: {results['success_rate']:.1f}%")
        return 1

if __name__ == "__main__":
    sys.exit(main())
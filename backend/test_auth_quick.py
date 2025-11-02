"""Quick test of authentication"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("="*70)
print("TESTING AUTHENTICATION")
print("="*70)

# Test 1: Login
print("\n1. Testing Login...")
try:
    response = requests.post(
        f"{BASE_URL}/api/auth1/login",
        json={"name": "Mabrouka"},
        headers={"Content-Type": "application/json"}
    )
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        token = data.get('access_token')
        print(f"✅ Login successful!")
        print(f"Token: {token[:50]}...")
        print(f"Message: {data.get('message_tn')}")
        
        # Test 2: Use token
        print("\n2. Testing Protected Endpoint...")
        headers = {"Authorization": f"Bearer {token}"}
        
        response2 = requests.get(
            f"{BASE_URL}/api/auth1/me",
            headers=headers
        )
        print(f"Status: {response2.status_code}")
        
        if response2.status_code == 200:
            user_data = response2.json()
            print(f"✅ Auth working!")
            print(f"User: {user_data.get('name')}")
        else:
            print(f"❌ Auth failed: {response2.text}")
            
        # Test 3: Story endpoint
        print("\n3. Testing Story Endpoint...")
        response3 = requests.get(
            f"{BASE_URL}/api/story/soil-status",
            headers=headers
        )
        print(f"Status: {response3.status_code}")
        
        if response3.status_code == 200:
            story = response3.json()
            print(f"✅ Story endpoint working!")
            print(f"Story: {story.get('story', {}).get('main_text', '')[:100]}")
        else:
            print(f"❌ Story failed: {response3.text}")
            
    else:
        print(f"❌ Login failed: {response.text}")
        
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70)

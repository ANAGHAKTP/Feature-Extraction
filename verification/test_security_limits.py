import requests
import io

URL = "http://localhost:5000/process"

# Test 1: Unsupported mime type
def test_unsupported_type():
    print("Testing unsupported file type...")
    files = {'image': ('test.txt', b'this is a text file', 'text/plain')}
    response = requests.post(URL, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 400
    assert response.json() == {'error': 'Unsupported file type'}
    print("Unsupported type test passed!\n")

# Test 2: File too large
def test_file_too_large():
    print("Testing file too large (> 5MB)...")
    large_data = b'0' * (5 * 1024 * 1024 + 10)
    files = {'image': ('large.jpg', large_data, 'image/jpeg')}
    response = requests.post(URL, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 413
    assert response.json() == {'error': 'File too large (max 5MB)'}
    print("File too large test passed!\n")

# Test 3: Valid file
def test_valid_file():
    print("Testing valid file (demo1.jpg)...")
    with open('demo1.jpg', 'rb') as f:
        files = {'image': ('demo1.jpg', f, 'image/jpeg')}
        response = requests.post(URL, files=files)
        print(f"Status Code: {response.status_code}")
        assert response.status_code == 200
        assert 'original' in response.json()
        print("Valid file test passed!\n")

if __name__ == '__main__':
    test_unsupported_type()
    test_file_too_large()
    test_valid_file()

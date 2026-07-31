import io
import pytest
from app import app, MAX_FILE_SIZE

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_missing_file(client):
    response = client.post('/process')
    assert response.status_code == 400
    assert response.json['error'] == 'No image provided'

def test_no_selected_file(client):
    data = {'image': (io.BytesIO(b""), '')}
    response = client.post('/process', data=data, content_type='multipart/form-data')
    assert response.status_code == 400
    assert response.json['error'] == 'No selected file'

def test_invalid_extension(client):
    data = {'image': (io.BytesIO(b"dummy"), 'test.txt')}
    response = client.post('/process', data=data, content_type='multipart/form-data')
    assert response.status_code == 400
    assert response.json['error'] == 'File type not allowed'

def test_invalid_mimetype(client):
    # Werkzeug uses the tuple format (stream, filename, content_type) to set mimetype
    data = {'image': (io.BytesIO(b"dummy"), 'test.png', 'text/plain')}
    response = client.post('/process', data=data, content_type='multipart/form-data')
    assert response.status_code == 415
    assert response.json['error'] == 'Mimetype not allowed'

def test_oversized_file(client):
    # Content larger than MAX_FILE_SIZE
    large_content = b"0" * (MAX_FILE_SIZE + 10)
    data = {'image': (io.BytesIO(large_content), 'test.png', 'image/png')}
    response = client.post('/process', data=data, content_type='multipart/form-data')
    assert response.status_code == 413
    assert response.json['error'] == 'File too large'

def test_oversized_file_content_length(client):
    # Simulate a request where the content_length is provided and too large
    data = {'image': (io.BytesIO(b"small content"), 'test.png', 'image/png')}
    # Forwerkzeug test client to keep our content length, we might need to be tricky,
    # but let's just make the actual body large without reading it all, or just let Werkzeug set it
    # Werkzeug calculates content_length automatically from data.
    # Let's mock request.content_length by using environ_overrides
    response = client.post(
        '/process',
        data=data,
        content_type='multipart/form-data',
        environ_overrides={'CONTENT_LENGTH': str(MAX_FILE_SIZE + 10)}
    )
    # Werkzeug might throw a 400 if we give a fake content_length and it tries to parse form data.
    # To avoid parsing failure before our check, maybe our check runs first!
    assert response.status_code == 413
    assert response.json['error'] == 'File too large'

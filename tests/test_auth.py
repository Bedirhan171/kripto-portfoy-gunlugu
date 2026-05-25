def test_register_success(client, app):
    """Test that a new user can successfully register."""
    response = client.post('/auth/register', data={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)
    
    # Check that we are redirected to the login page (or get a success message)
    assert response.status_code == 200
    assert b"Tebrikler" in response.data or b"Kayit Ol" not in response.data

def test_register_duplicate_username(client, init_database):
    """Test that registering with an existing username fails."""
    # testuser already exists via init_database fixture
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'another@example.com',
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Bu kullanici adi zaten alinmis" in response.data

def test_login_success(client, init_database):
    """Test that an existing user can log in with valid credentials."""
    response = client.post('/auth/login', data={
        'login_id': 'testuser',
        'password': 'password123'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    # Should see the logged in user name on the navbar
    assert b"Merhaba, testuser" in response.data

def test_login_failure(client, init_database):
    """Test that logging in with an invalid password fails."""
    response = client.post('/auth/login', data={
        'login_id': 'testuser',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert b"Gecersiz kullanici adi veya sifre" in response.data

def test_logout(client, init_database):
    """Test that a logged-in user can log out successfully."""
    # First log in
    client.post('/auth/login', data={
        'login_id': 'testuser',
        'password': 'password123'
    }, follow_redirects=True)
    
    # Then log out
    response = client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"Basariyla cikis yaptiniz" in response.data
    assert b"Giris Yap" in response.data

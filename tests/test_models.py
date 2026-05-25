from app.models import User

def test_password_hashing():
    """Test that setting a password hashes it, and checking works correctly."""
    u = User(username="hashuser", email="hash@example.com")
    u.set_password("mypassword")
    
    # Check that it doesn't store plain text
    assert u.password_hash != "mypassword"
    # Check correct password
    assert u.check_password("mypassword") is True
    # Check incorrect password
    assert u.check_password("wrongpassword") is False

def test_password_salts_are_random():
    """Test that two identical passwords yield different hashes due to salts."""
    u1 = User(username="user1", email="user1@example.com")
    u1.set_password("mypassword")
    
    u2 = User(username="user2", email="user2@example.com")
    u2.set_password("mypassword")
    
    assert u1.password_hash != u2.password_hash

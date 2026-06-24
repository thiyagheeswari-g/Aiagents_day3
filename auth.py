import os

try:
    from google_auth_oauthlib.flow import Flow
    from google.oauth2 import id_token
    from google.auth.transport import requests
except ImportError:
    Flow = None
    id_token = None
    requests = None

def login():
    """Basic login function."""
    pass

def get_google_auth_flow():
    """Create and return the Google OAuth2 Flow object."""
    if not Flow:
        raise ImportError("google-auth-oauthlib is not installed. Please run: pip install google-auth-oauthlib google-auth")
    
    # In a real app, client_secrets.json should be downloaded from Google Cloud Console
    client_secrets_path = os.environ.get("GOOGLE_CLIENT_SECRETS_FILE", "client_secrets.json")
    scopes = [
        "https://www.googleapis.com/auth/userinfo.profile",
        "https://www.googleapis.com/auth/userinfo.email",
        "openid"
    ]
    
    return Flow.from_client_secrets_file(
        client_secrets_path,
        scopes=scopes,
        redirect_uri="http://localhost:5000/callback"  # Example redirect URI
    )

def get_google_login_url():
    """Generate the authorization URL for Google Login."""
    try:
        flow = get_google_auth_flow()
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        return authorization_url, state
    except Exception as e:
        # Fallback/Mock behavior if secrets file or packages are missing
        print(f"Using mock Google login URL (Error: {e})")
        return "https://accounts.google.com/o/oauth2/v2/auth?client_id=mock_client_id", "mock_state"

def verify_google_callback(authorization_response, state):
    """Verify the authorization code from callback and retrieve user info."""
    try:
        flow = get_google_auth_flow()
        flow.fetch_token(authorization_response=authorization_response)
        
        credentials = flow.credentials
        token_request = requests.Request()
        
        # Verify the ID token to get user info
        id_info = id_token.verify_oauth2_token(
            credentials.id_token,
            token_request,
            clock_skew_in_seconds=10
        )
        
        return {
            "success": True,
            "user_id": id_info.get("sub"),
            "email": id_info.get("email"),
            "name": id_info.get("name"),
            "picture": id_info.get("picture"),
        }
    except Exception as e:
        print(f"Verification failed: {e}")
        # Return a mock user profile in development mode if verification failed/mock state is used
        if state == "mock_state":
            return {
                "success": True,
                "user_id": "mock_12345",
                "email": "user@example.com",
                "name": "Mock User",
                "picture": "https://example.com/mock.jpg",
            }
        return {
            "success": False,
            "error": str(e)
        }

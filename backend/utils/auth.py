import os
import requests
from fastapi import HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt

class CognitoAuth:
    def __init__(self):
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.user_pool_id = os.getenv("COGNITO_USER_POOL_ID")
        self.client_id = os.getenv("COGNITO_CLIENT_ID")
        self.keys_url = f"https://cognito-idp.{self.region}.amazonaws.com/{self.user_pool_id}/.well-known/jwks.json"
        self._jwks = None

    @property
    def jwks(self):
        if self._jwks is None:
            self._jwks = requests.get(self.keys_url).json()
        return self._jwks

    async def verify_token(self, auth: HTTPAuthorizationCredentials = Security(HTTPBearer())):
        token = auth.credentials
        try:
            unverified_header = jwt.get_unverified_header(token)
            rsa_key = {}
            for key in self.jwks["keys"]:
                if key["kid"] == unverified_header["kid"]:
                    rsa_key = {
                        "kty": key["kty"],
                        "kid": key["kid"],
                        "use": key["use"],
                        "n": key["n"],
                        "e": key["e"]
                    }
            if rsa_key:
                payload = jwt.decode(
                    token,
                    rsa_key,
                    algorithms=["RS256"],
                    audience=self.client_id,
                    issuer=f"https://cognito-idp.{self.region}.amazonaws.com/{self.user_pool_id}"
                )
                return payload
        except Exception as e:
            raise HTTPException(status_code=401, detail=f"Invalid authentication credentials: {str(e)}")
        
        raise HTTPException(status_code=401, detail="Unable to find appropriate key")

auth_scheme = CognitoAuth()
get_current_user = auth_scheme.verify_token

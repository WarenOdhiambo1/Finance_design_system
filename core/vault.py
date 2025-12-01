import os
import json
from cryptography.fernet import Fernet
from typing import Dict, Optional
import base64

class Vault:
    """Encrypts/Decrypts credentials locally"""
    
    def __init__(self, key_file: str = '.titanflow_key'):
        self.key_file = key_file
        self.credentials_file = '.titanflow_creds'
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)
    
    def _load_or_create_key(self) -> bytes:
        """Load existing key or create new one"""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            return key
    
    def store_credentials(self, broker: str, credentials: Dict[str, str]) -> bool:
        """Store encrypted credentials"""
        try:
            # Load existing credentials
            all_creds = self._load_all_credentials()
            
            # Add new credentials
            all_creds[broker] = credentials
            
            # Encrypt and save
            encrypted_data = self.cipher.encrypt(json.dumps(all_creds).encode())
            
            with open(self.credentials_file, 'wb') as f:
                f.write(encrypted_data)
            
            return True
        except Exception as e:
            print(f"Failed to store credentials: {e}")
            return False
    
    def get_credentials(self, broker: str) -> Optional[Dict[str, str]]:
        """Retrieve decrypted credentials"""
        try:
            all_creds = self._load_all_credentials()
            return all_creds.get(broker)
        except Exception as e:
            print(f"Failed to retrieve credentials: {e}")
            return None
    
    def _load_all_credentials(self) -> Dict[str, Dict[str, str]]:
        """Load and decrypt all credentials"""
        if not os.path.exists(self.credentials_file):
            return {}
        
        try:
            with open(self.credentials_file, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.cipher.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except Exception:
            return {}
    
    def delete_credentials(self, broker: str) -> bool:
        """Delete credentials for specific broker"""
        try:
            all_creds = self._load_all_credentials()
            if broker in all_creds:
                del all_creds[broker]
                
                encrypted_data = self.cipher.encrypt(json.dumps(all_creds).encode())
                with open(self.credentials_file, 'wb') as f:
                    f.write(encrypted_data)
            
            return True
        except Exception as e:
            print(f"Failed to delete credentials: {e}")
            return False
    
    def clear_all(self) -> bool:
        """Clear all stored credentials"""
        try:
            if os.path.exists(self.credentials_file):
                os.remove(self.credentials_file)
            if os.path.exists(self.key_file):
                os.remove(self.key_file)
            return True
        except Exception as e:
            print(f"Failed to clear credentials: {e}")
            return False
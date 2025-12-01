import time
import random
from typing import Dict, Optional
from core.vault import Vault

class SessionManager:
    """Handles HFM login with stealth timings"""
    
    def __init__(self):
        self.vault = Vault()
        self.session_active = False
        self.last_activity = None
        
    def login_hfm(self, credentials: Dict[str, str]) -> bool:
        """Login to HFM with randomized stealth timings"""
        try:
            # Stealth timing - randomized delays
            self._stealth_delay(2.0, 5.0)
            
            # Simulate human-like behavior
            self._simulate_human_interaction()
            
            # Store encrypted credentials
            self.vault.store_credentials('hfm', credentials)
            
            self.session_active = True
            self.last_activity = time.time()
            
            return True
        except Exception as e:
            print(f"HFM login failed: {e}")
            return False
    
    def maintain_session(self) -> bool:
        """Maintain active session with periodic activity"""
        if not self.session_active:
            return False
            
        current_time = time.time()
        
        # Check if session needs refresh (every 30 minutes)
        if current_time - self.last_activity > 1800:
            return self._refresh_session()
        
        return True
    
    def handle_captcha_pause(self) -> bool:
        """Handle human verification pause"""
        print("Human verification required - system paused")
        
        # Wait for manual intervention
        while True:
            user_input = input("Press 'c' to continue after solving captcha: ")
            if user_input.lower() == 'c':
                break
            time.sleep(1)
        
        self.last_activity = time.time()
        return True
    
    def _stealth_delay(self, min_seconds: float, max_seconds: float):
        """Random delay to avoid detection"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def _simulate_human_interaction(self):
        """Simulate human-like interaction patterns"""
        # Random micro-delays
        for _ in range(random.randint(2, 5)):
            time.sleep(random.uniform(0.1, 0.3))
    
    def _refresh_session(self) -> bool:
        """Refresh session to prevent timeout"""
        try:
            self._stealth_delay(1.0, 3.0)
            self.last_activity = time.time()
            return True
        except Exception as e:
            print(f"Session refresh failed: {e}")
            return False
    
    def logout(self):
        """Logout and cleanup session"""
        self.session_active = False
        self.last_activity = None
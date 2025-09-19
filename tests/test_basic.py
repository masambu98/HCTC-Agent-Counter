"""Basic tests for the HCTC Agent Counter application."""
import unittest
import os
import sys
from pathlib import Path

# Add the parent directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

class TestBasicFunctionality(unittest.TestCase):
    """Basic test cases for the application."""
    
    def test_imports(self):
        """Test that the main module can be imported."""
        try:
            import agent_counter_app
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import agent_counter_app: {e}")
            
    def test_requirements_exist(self):
        """Test that requirements files exist."""
        self.assertTrue(os.path.exists('requirements.txt'))
        self.assertTrue(os.path.exists('dev_requirements.txt'))
        
    def test_assets_exist(self):
        """Test that required assets exist."""
        self.assertTrue(os.path.exists('assets/icon.ico'))

if __name__ == '__main__':
    unittest.main()

#!/usr/bin/env python3
"""
Run database migrations.
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def main():
    """Run Alembic migrations."""
    os.chdir(project_root)
    
    # Run alembic upgrade
    os.system("alembic upgrade head")
    print("✅ Migrations completed")

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Initialize database and run migrations.
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from flask import Flask
from trend_stock.database.db import init_db, db
from trend_stock.database.models import User, Analysis, AnalysisResult, Job

def main():
    """Initialize database."""
    app = Flask(__name__)
    init_db(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database initialized successfully")
        print(f"✅ Created tables: users, analyses, analysis_results, jobs")

if __name__ == '__main__':
    main()

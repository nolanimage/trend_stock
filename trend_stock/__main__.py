#!/usr/bin/env python3
"""
Main entry point for the trend_stock package.
Run with: python -m trend_stock
"""
from trend_stock.app import app

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False)

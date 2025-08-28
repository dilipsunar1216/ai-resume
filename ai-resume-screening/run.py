#!/usr/bin/env python3
"""
AI-Based Resume Screening and Interview Automation System
Run script for the Flask application
"""

import os
import sys
from app import create_app

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main application entry point."""

    # Determine configuration based on environment
    config_name = os.environ.get('FLASK_ENV', 'development')

    # Create Flask application
    app = create_app(config_name)

    # Get configuration from environment variables
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() in ['true', '1', 'yes']

    print(f"""
╔══════════════════════════════════════════════════════════════════════╗
║                AI Resume Screening & Interview Automation            ║
║                                                                      ║
║  🚀 Starting application...                                          ║
║  📊 Dashboard: http://{host}:{port}                            ║
║  🔧 Environment: {config_name}                                        ║
║  🐛 Debug Mode: {debug}                                              ║
║                                                                      ║
║  Features Available:                                                 ║
║  • Resume Parsing & Analysis                                         ║
║  • Intelligent Candidate Ranking                                     ║
║  • Bias Detection & Fairness Monitoring                             ║
║  • Automated Interview Scheduling                                    ║
║  • Real-time Analytics Dashboard                                     ║
║                                                                      ║
║  📚 API Documentation: http://{host}:{port}/api/health        ║
╚══════════════════════════════════════════════════════════════════════╝
    """)

    try:
        # Run the application
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

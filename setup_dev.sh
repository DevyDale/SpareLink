#!/bin/bash

# 🚗 CARSPHERE - Development Setup Script
# This script sets up your development environment

echo "🚗 CARSPHERE - Setting up development environment..."
echo "=================================================="

# Navigate to backend directory
cd backend/project

# Create virtual environment if it doesn't exist
if [ ! -d "../../venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv ../../venv
fi

# Activate virtual environment
echo "✅ Activating virtual environment..."
source ../../venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f "../.env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "📝 Please copy .env.example to .env and configure it"
    cp ../.env.example ../.env
fi

# Run migrations
echo "🔄 Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser prompt
echo ""
read -p "🔐 Would you like to create a superuser? (y/n): " create_superuser
if [ "$create_superuser" = "y" ]; then
    python manage.py createsuperuser
fi

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To start the development servers, run:"
echo ""
echo "   Terminal 1 (Django):    python manage.py runserver"
echo "   Terminal 2 (Celery):    celery -A project worker -l info"
echo "   Terminal 3 (Beat):      celery -A project beat -l info"
echo ""
echo "📚 Documentation: See CARSPHERE_DOCUMENTATION.md"
echo ""
echo "=================================================="

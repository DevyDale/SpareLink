#!/bin/bash

# CARSPHERE Frontend Deployment Script
# This script helps deploy both Flutter and React frontends

set -e  # Exit on error

echo "🚀 CARSPHERE Frontend Deployment Script"
echo "========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if running from project root
if [ ! -d "sparelink" ] || [ ! -d "web-app" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# Main menu
echo "Select deployment option:"
echo "1) Deploy Flutter Mobile App (Android)"
echo "2) Deploy Flutter Mobile App (iOS)"
echo "3) Deploy React Web App"
echo "4) Deploy Both (Flutter + Web)"
echo "5) Setup Environment Variables"
echo "6) Run Development Servers"
echo ""
read -p "Enter your choice (1-6): " choice

case $choice in
    1)
        print_info "Building Flutter Android App..."
        cd sparelink
        
        # Check Flutter installation
        if ! command -v flutter &> /dev/null; then
            print_error "Flutter is not installed. Please install Flutter first."
            exit 1
        fi
        
        print_info "Running flutter pub get..."
        flutter pub get
        
        print_info "Building release APK..."
        flutter build apk --release
        
        if [ $? -eq 0 ]; then
            print_success "Android APK built successfully!"
            print_info "APK location: build/app/outputs/flutter-apk/app-release.apk"
            
            # Optional: Build App Bundle
            read -p "Do you want to build App Bundle for Play Store? (y/n): " build_bundle
            if [ "$build_bundle" = "y" ]; then
                print_info "Building App Bundle..."
                flutter build appbundle --release
                print_success "App Bundle built successfully!"
                print_info "AAB location: build/app/outputs/bundle/release/app-release.aab"
            fi
        else
            print_error "Flutter build failed"
            exit 1
        fi
        
        cd ..
        ;;
        
    2)
        print_info "Building Flutter iOS App..."
        cd sparelink
        
        if ! command -v flutter &> /dev/null; then
            print_error "Flutter is not installed. Please install Flutter first."
            exit 1
        fi
        
        if [[ "$OSTYPE" != "darwin"* ]]; then
            print_error "iOS builds can only be created on macOS"
            exit 1
        fi
        
        print_info "Running flutter pub get..."
        flutter pub get
        
        print_info "Building iOS release..."
        flutter build ios --release --no-codesign
        
        if [ $? -eq 0 ]; then
            print_success "iOS build completed!"
            print_info "Opening Xcode workspace..."
            open ios/Runner.xcworkspace
            print_info "Complete the build in Xcode and upload to App Store Connect"
        else
            print_error "Flutter iOS build failed"
            exit 1
        fi
        
        cd ..
        ;;
        
    3)
        print_info "Building React Web App..."
        cd web-app
        
        # Check if node_modules exists
        if [ ! -d "node_modules" ]; then
            print_info "Installing dependencies..."
            npm install
        fi
        
        # Check for .env file
        if [ ! -f ".env" ]; then
            print_error ".env file not found. Creating template..."
            cat > .env << EOF
VITE_API_BASE_URL=https://api.carsphere.com/api
VITE_GOOGLE_CLIENT_ID=your_google_client_id_here
VITE_STRIPE_PUBLISHABLE_KEY=your_stripe_key_here
VITE_GOOGLE_MAPS_API_KEY=your_maps_key_here
VITE_ONESIGNAL_APP_ID=your_onesignal_id_here
EOF
            print_info "Please update .env file with your credentials"
            exit 1
        fi
        
        print_info "Building production bundle..."
        npm run build
        
        if [ $? -eq 0 ]; then
            print_success "Web app built successfully!"
            print_info "Build output: dist/"
            
            echo ""
            echo "Deployment options:"
            echo "1) Deploy to Vercel"
            echo "2) Deploy to Netlify"
            echo "3) Deploy to AWS S3"
            echo "4) Copy to local server"
            echo "5) Skip deployment"
            echo ""
            read -p "Choose deployment target (1-5): " deploy_choice
            
            case $deploy_choice in
                1)
                    if command -v vercel &> /dev/null; then
                        print_info "Deploying to Vercel..."
                        vercel --prod
                    else
                        print_error "Vercel CLI not installed. Run: npm install -g vercel"
                    fi
                    ;;
                2)
                    if command -v netlify &> /dev/null; then
                        print_info "Deploying to Netlify..."
                        netlify deploy --prod --dir=dist
                    else
                        print_error "Netlify CLI not installed. Run: npm install -g netlify-cli"
                    fi
                    ;;
                3)
                    read -p "Enter S3 bucket name: " bucket_name
                    print_info "Deploying to AWS S3..."
                    aws s3 sync dist/ s3://$bucket_name --delete
                    print_success "Deployed to S3!"
                    ;;
                4)
                    read -p "Enter server path (e.g., /var/www/html): " server_path
                    print_info "Copying files to $server_path..."
                    sudo cp -r dist/* $server_path/
                    print_success "Files copied successfully!"
                    ;;
                5)
                    print_info "Skipping deployment"
                    ;;
            esac
        else
            print_error "Web app build failed"
            exit 1
        fi
        
        cd ..
        ;;
        
    4)
        print_info "Deploying both frontends..."
        $0 1  # Deploy Android
        $0 3  # Deploy Web
        ;;
        
    5)
        print_info "Setting up environment variables..."
        
        # Web app .env
        if [ ! -f "web-app/.env" ]; then
            print_info "Creating web-app/.env..."
            cat > web-app/.env << EOF
VITE_API_BASE_URL=http://localhost:8000/api
VITE_GOOGLE_CLIENT_ID=
VITE_STRIPE_PUBLISHABLE_KEY=
VITE_GOOGLE_MAPS_API_KEY=
VITE_ONESIGNAL_APP_ID=
EOF
            print_success "Created web-app/.env"
        fi
        
        # Flutter constants (if needed)
        print_info "Update Flutter constants in: sparelink/lib/core/constants/api_constants.dart"
        
        print_success "Environment setup complete!"
        print_info "Please fill in the API keys in .env files"
        ;;
        
    6)
        print_info "Starting development servers..."
        
        # Start backend in background
        print_info "Starting Django backend..."
        cd backend/project
        if [ -d "venv" ]; then
            source venv/bin/activate
            python manage.py runserver &
            BACKEND_PID=$!
            print_success "Backend started on http://localhost:8000"
        else
            print_error "Backend venv not found"
        fi
        cd ../..
        
        # Start web app
        print_info "Starting React web app..."
        cd web-app
        if [ -d "node_modules" ]; then
            npm run dev &
            WEB_PID=$!
            print_success "Web app started on http://localhost:3000"
        else
            print_info "Installing dependencies first..."
            npm install
            npm run dev &
            WEB_PID=$!
        fi
        cd ..
        
        # Flutter
        print_info "To start Flutter app, run: cd sparelink && flutter run"
        
        echo ""
        print_success "Development servers started!"
        print_info "Press Ctrl+C to stop all servers"
        
        # Wait for interrupt
        wait
        
        # Cleanup
        kill $BACKEND_PID $WEB_PID 2>/dev/null
        ;;
        
    *)
        print_error "Invalid choice"
        exit 1
        ;;
esac

echo ""
print_success "Deployment script completed!"

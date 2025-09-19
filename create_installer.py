import os
import sys
import shutil
import subprocess
from pathlib import Path

def create_installer():
    print("🚀 Creating HCTC Agent Counter Installer...")
    
    # Configuration
    app_name = "HCTC_Agent_Counter"
    version = "1.0.0"
    build_dir = "build"
    dist_dir = "dist"
    installer_dir = "installer"
    
    # Clean up previous builds
    for dir_path in [build_dir, dist_dir, installer_dir]:
        if os.path.exists(dir_path):
            shutil.rmtree(dir_path)
    
    # Create PyInstaller command
    pyinstaller_cmd = [
        'pyinstaller',
        'agent_counter_app.py',
        '--name', app_name,
        '--onefile',
        '--windowed',
        '--add-data', 'assets;assets',
        '--noconfirm',
        '--clean'
    ]
    
    # Add icon if exists
    if os.path.exists('assets/icon.ico'):
        pyinstaller_cmd.extend(['--icon', 'assets/icon.ico'])
    
    print("🔨 Building executable...")
    subprocess.run(pyinstaller_cmd, check=True)
    
    print("📦 Creating installer package...")
    # Create installer directory structure
    os.makedirs(installer_dir, exist_ok=True)
    
    # Copy necessary files
    if os.path.exists('assets'):
        shutil.copytree('assets', os.path.join(installer_dir, 'assets'))
    
    # Copy the built executable
    if os.path.exists(os.path.join(dist_dir, f"{app_name}.exe")):
        shutil.copy2(os.path.join(dist_dir, f"{app_name}.exe"), installer_dir)
    
    # Copy documentation and license
    for file in ['README.md', 'LICENSE']:
        if os.path.exists(file):
            shutil.copy2(file, installer_dir)
    
    # Create a simple batch file to run the application
    with open(os.path.join(installer_dir, 'run.bat'), 'w') as f:
        f.write('@echo off\n')
        f.write('start "" "%~dp0\\HCTC_Agent_Counter.exe"\n')
    
    # Create a simple uninstaller
    with open(os.path.join(installer_dir, 'uninstall.bat'), 'w') as f:
        f.write('@echo off\n')
        f.write('echo Uninstalling HCTC Agent Counter...\n')
        f.write('timeout /t 2 /nobreak >nul\n')
        f.write('echo Uninstallation complete!\n')
        f.write('pause\n')
    
    print("✅ Installer package created successfully!")
    print(f"📁 Installer files are in the '{installer_dir}' directory")
    print("\nNext steps:")
    print(f"1. Test the application in the '{installer_dir}' folder")
    print("2. Create a ZIP archive of the installer directory for distribution")
    print("3. Consider using a proper installer builder like Inno Setup or NSIS for a professional installer")

if __name__ == "__main__":
    try:
        create_installer()
    except Exception as e:
        print(f"❌ Error creating installer: {e}")
        sys.exit(1)

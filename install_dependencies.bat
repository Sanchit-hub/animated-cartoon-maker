@echo off
echo ============================================================
echo Installing Cartoon Animator Dependencies
echo ============================================================
echo.

echo [1/3] Installing PyTorch (this may take a while)...
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

echo.
echo [2/3] Installing core packages...
pip install opencv-python pillow pyyaml flask

echo.
echo [3/3] Installing video/audio packages...
pip install imageio imageio-ffmpeg moviepy gdown

echo.
echo ============================================================
echo Installation Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Run: python download_checkpoint.py
echo 2. Run: python app.py
echo 3. Open: http://localhost:5000
echo.
pause

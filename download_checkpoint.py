"""
Download pre-trained checkpoint for animation
"""
import os
import gdown


def download_vox_checkpoint():
    """Download VoxCeleb checkpoint"""
    os.makedirs('checkpoints', exist_ok=True)
    
    checkpoint_path = 'checkpoints/vox-cpk.pth.tar'
    
    if os.path.exists(checkpoint_path):
        print(f"✓ Checkpoint already exists at {checkpoint_path}")
        return True
    
    print("Downloading VoxCeleb checkpoint...")
    print("This may take a few minutes...")
    
    url = 'https://drive.google.com/uc?id=1PyQJmkdCsAkOYwUyaj_l-l0as-iLDgeH'
    
    try:
        gdown.download(url, checkpoint_path, quiet=False)
        print(f"\n✓ Successfully downloaded checkpoint to {checkpoint_path}")
        return True
    except Exception as e:
        print(f"\n✗ Error downloading checkpoint: {e}")
        print("\nManual download instructions:")
        print("1. Visit: https://drive.google.com/open?id=1PyQJmkdCsAkOYwUyaj_l-l0as-iLDgeH")
        print("2. Download the file")
        print(f"3. Save it as: {checkpoint_path}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("CARTOON ANIMATOR - Checkpoint Downloader")
    print("=" * 60)
    download_vox_checkpoint()

# 🚀 Quick Start Guide

Get your Cartoon Animator running in 5 minutes!

## Step 1: Install Dependencies (2 min)

```bash
pip install -r requirements.txt
```

This installs:
- PyTorch (deep learning)
- OpenCV (image processing)
- MoviePy (video/audio handling)
- Flask (web interface)
- And more...

## Step 2: Download Model (1 min)

```bash
python download_checkpoint.py
```

Or download manually:
1. Visit: https://drive.google.com/open?id=1PyQJmkdCsAkOYwUyaj_l-l0as-iLDgeH
2. Save as: `checkpoints/vox-cpk.pth.tar`

## Step 3: Create Directories

```bash
mkdir checkpoints uploads output
```

## Step 4: Run! (2 min)

### Option A: Web Interface (Easiest)

```bash
python app.py
```

Then open http://localhost:5000 in your browser!

### Option B: Command Line

```bash
python cartoon_animator.py your_photo.jpg reference_video.mp4 output.mp4
```

## 🎉 Done!

You should now have an animated cartoon with synced audio!

## 📝 Tips

### For Best Results:
- Use clear, well-lit photos
- Choose reference videos with similar poses
- Videos with audio work best
- Start with short videos (10-30 seconds)

### Cartoon Styles:
- **Advanced** - Best quality (recommended)
- **Bilateral** - Smooth and clean
- **Pencil** - Sketch-like effect
- **Stylization** - Artistic look

## 🆘 Troubleshooting

### "No module named 'torch'"
```bash
pip install torch torchvision
```

### "Checkpoint not found"
Run `python download_checkpoint.py` again

### Slow processing?
- Use GPU if available (much faster!)
- Try shorter videos
- Reduce video resolution

## 🎯 Example Workflow

1. Take a selfie or use any photo
2. Find a video of someone talking/singing
3. Run the animator
4. Get an animated cartoon that talks!

## 📖 Next Steps

- Read the full [README.md](README.md)
- Try different cartoon styles
- Experiment with different videos
- Share your creations!

---

**Happy Animating! 🎭**

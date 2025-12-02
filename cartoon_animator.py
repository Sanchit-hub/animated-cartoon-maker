"""
Main pipeline: Cartoonify image + Animate with audio
"""
import os
import yaml
import torch
import numpy as np
import imageio
from PIL import Image
import cv2
import warnings
try:
    from moviepy.editor import VideoFileClip, AudioFileClip
except ImportError:
    from moviepy import VideoFileClip, AudioFileClip

warnings.filterwarnings("ignore")

from cartoonify import cartoonify_advanced, enhance_cartoon
from modules.keypoint_detector import KPDetector
from modules.generator import OcclusionAwareGenerator


def load_models(config_path='config/vox-256.yaml', checkpoint_path='checkpoints/vox-cpk.pth.tar', device='cuda'):
    """Load animation models"""
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    generator = OcclusionAwareGenerator(**config['model_params']['generator_params'],
                                        **config['model_params']['common_params'])
    kp_detector = KPDetector(**config['model_params']['kp_detector_params'],
                             **config['model_params']['common_params'])
    
    checkpoint = torch.load(checkpoint_path, map_location=device)
    generator.load_state_dict(checkpoint['generator'])
    kp_detector.load_state_dict(checkpoint['kp_detector'])
    
    generator = generator.to(device)
    kp_detector = kp_detector.to(device)
    
    generator.eval()
    kp_detector.eval()
    
    return generator, kp_detector


def normalize_kp(kp_source, kp_driving, kp_driving_initial, adapt_movement_scale=True,
                 use_relative_movement=True, use_relative_jacobian=True):
    """Normalize keypoints"""
    if adapt_movement_scale:
        source_area = torch.abs(kp_source['value'][..., 0].max() - kp_source['value'][..., 0].min()) * \
                      torch.abs(kp_source['value'][..., 1].max() - kp_source['value'][..., 1].min())
        driving_area = torch.abs(kp_driving_initial['value'][..., 0].max() - kp_driving_initial['value'][..., 0].min()) * \
                       torch.abs(kp_driving_initial['value'][..., 1].max() - kp_driving_initial['value'][..., 1].min())
        adapt_movement_scale = torch.sqrt(source_area / driving_area)
    else:
        adapt_movement_scale = 1

    kp_new = {k: v for k, v in kp_driving.items()}

    if use_relative_movement:
        kp_value_diff = (kp_driving['value'] - kp_driving_initial['value'])
        kp_value_diff *= adapt_movement_scale
        kp_new['value'] = kp_value_diff + kp_source['value']

        if use_relative_jacobian and 'jacobian' in kp_driving:
            jacobian_diff = torch.matmul(kp_driving['jacobian'], torch.inverse(kp_driving_initial['jacobian']))
            kp_new['jacobian'] = torch.matmul(jacobian_diff, kp_source['jacobian'])

    return kp_new


def cartoonify_and_animate(source_image_path, driving_video_path, output_path,
                          cartoon_method='advanced', config_path='config/vox-256.yaml',
                          checkpoint_path='checkpoints/vox-cpk.pth.tar', device='cuda'):
    """
    Complete pipeline: Cartoonify image + Animate with audio
    
    Args:
        source_image_path: Path to source image
        driving_video_path: Path to driving video (with audio)
        output_path: Path to save output video
        cartoon_method: Cartoonification method
        config_path: Model config path
        checkpoint_path: Model checkpoint path
        device: 'cuda' or 'cpu'
    """
    print("=" * 60)
    print("CARTOON ANIMATOR PIPELINE")
    print("=" * 60)
    
    # Step 1: Load and cartoonify source image
    print("\n[1/5] Loading and cartoonifying source image...")
    source_img = Image.open(source_image_path)
    source_img = np.array(source_img)
    
    # Cartoonify
    cartoon_img = cartoonify_advanced(source_img)
    cartoon_img = enhance_cartoon(cartoon_img)
    
    # Save cartoonified image
    cartoon_path = output_path.replace('.mp4', '_cartoon.png')
    Image.fromarray(cartoon_img).save(cartoon_path)
    print(f"   ✓ Cartoonified image saved to: {cartoon_path}")
    
    # Resize for animation
    source_image = cv2.resize(cartoon_img, (256, 256)) / 255.0
    source_image = source_image[..., :3]
    
    # Step 2: Load driving video
    print("\n[2/5] Loading driving video...")
    reader = imageio.get_reader(driving_video_path)
    fps = reader.get_meta_data().get('fps', 25)
    driving_video = []
    try:
        for im in reader:
            driving_video.append(im)
    except RuntimeError:
        pass
    reader.close()
    
    print(f"   ✓ Loaded {len(driving_video)} frames at {fps} FPS")
    driving_video = [cv2.resize(frame, (256, 256)) / 255.0 for frame in driving_video]
    driving_video = [frame[..., :3] for frame in driving_video]
    
    # Step 3: Load animation models
    print("\n[3/5] Loading animation models...")
    generator, kp_detector = load_models(config_path, checkpoint_path, device)
    print("   ✓ Models loaded successfully")
    
    # Step 4: Generate animation
    print("\n[4/5] Generating animation...")
    with torch.no_grad():
        predictions = []
        source = torch.tensor(source_image[np.newaxis].astype(np.float32)).permute(0, 3, 1, 2).to(device)
        driving = torch.tensor(np.array(driving_video)[np.newaxis].astype(np.float32)).permute(0, 4, 1, 2, 3)
        
        kp_source = kp_detector(source)
        kp_driving_initial = kp_detector(driving[:, :, 0].to(device))

        for frame_idx in range(driving.shape[2]):
            driving_frame = driving[:, :, frame_idx].to(device)
            kp_driving = kp_detector(driving_frame)
            kp_norm = normalize_kp(kp_source=kp_source, kp_driving=kp_driving,
                                   kp_driving_initial=kp_driving_initial)
            out = generator(source, kp_source=kp_source, kp_driving=kp_norm)
            predictions.append(np.transpose(out['prediction'].data.cpu().numpy(), [0, 2, 3, 1])[0])
            
            if (frame_idx + 1) % 10 == 0:
                print(f"   Progress: {frame_idx + 1}/{len(driving_video)} frames")
    
    print(f"   ✓ Animation complete!")
    
    # Step 5: Save video with audio
    print("\n[5/5] Adding audio and saving final video...")
    
    # Save video without audio first
    temp_video_path = output_path.replace('.mp4', '_temp.mp4')
    predictions_uint8 = [(frame * 255).astype(np.uint8) for frame in predictions]
    imageio.mimsave(temp_video_path, predictions_uint8, fps=fps)
    
    # Extract audio from driving video and combine
    try:
        video_clip = VideoFileClip(temp_video_path)
        driving_clip = VideoFileClip(driving_video_path)
        audio_clip = driving_clip.audio
        
        if audio_clip is not None:
            final_clip = video_clip.with_audio(audio_clip)
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac', logger=None)
            
            # Close all clips before removing temp file
            final_clip.close()
            video_clip.close()
            driving_clip.close()
            
            # Remove temp file
            if os.path.exists(temp_video_path):
                os.remove(temp_video_path)
            print(f"   ✓ Video with audio saved to: {output_path}")
        else:
            # No audio in source, close clips and rename temp file
            video_clip.close()
            driving_clip.close()
            if os.path.exists(output_path):
                os.remove(output_path)
            os.rename(temp_video_path, output_path)
            print(f"   ✓ Video (no audio) saved to: {output_path}")
    except Exception as e:
        print(f"   ⚠ Audio extraction failed: {e}")
        print(f"   ✓ Video (no audio) saved to: {temp_video_path}")
        try:
            if os.path.exists(output_path):
                os.remove(output_path)
            if os.path.exists(temp_video_path):
                os.rename(temp_video_path, output_path)
        except:
            pass
    
    print("\n" + "=" * 60)
    print("COMPLETE!")
    print("=" * 60)
    print(f"\nOutputs:")
    print(f"  - Cartoonified image: {cartoon_path}")
    print(f"  - Animated video: {output_path}")
    print("\n🎭 Your cartoon is ready!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 4:
        print("Usage: python cartoon_animator.py <source_image> <driving_video> <output_video>")
        print("\nExample:")
        print("  python cartoon_animator.py photo.jpg talking.mp4 result.mp4")
        sys.exit(1)
    
    source = sys.argv[1]
    driving = sys.argv[2]
    output = sys.argv[3]
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Using device: {device}")
    
    cartoonify_and_animate(source, driving, output, device=device)

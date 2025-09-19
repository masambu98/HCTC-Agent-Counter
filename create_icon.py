from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    # Create output directory if it doesn't exist
    os.makedirs('assets', exist_ok=True)
    
    # Create a new image with a white background
    size = (256, 256)
    background_color = (40, 62, 80)  # Dark blue
    text_color = (255, 255, 255)     # White
    
    # Create a new image with RGBA mode (for transparency support)
    image = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # Draw a rounded rectangle as background
    margin = 20
    draw.rounded_rectangle(
        [(margin, margin), (size[0]-margin, size[1]-margin)],
        radius=50,
        fill=background_color,
        outline=text_color,
        width=5
    )
    
    try:
        # Try to use a nice font if available
        font = ImageFont.truetype("arial.ttf", 120)
    except IOError:
        # Fall back to default font
        font = ImageFont.load_default()
    
    # Draw the text
    text = "HCTC"
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    position = ((size[0] - text_width) // 2, (size[1] - text_height) // 2 - 10)
    draw.text(position, text, font=font, fill=text_color)
    
    # Save as ICO file
    icon_path = os.path.join('assets', 'icon.ico')
    image.save(icon_path, sizes=[(256, 256)])
    
    print(f"✅ Icon created successfully at: {os.path.abspath(icon_path)}")

if __name__ == "__main__":
    create_icon()

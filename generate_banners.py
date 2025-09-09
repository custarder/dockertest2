#!/usr/bin/env python3
"""
Script to generate placeholder banner images for the Django project
"""

import json
import os
from PIL import Image, ImageDraw, ImageFont
import random

def create_placeholder_image(width, height, text, filename, bg_color=None):
    """Create a placeholder image with text"""
    if bg_color is None:
        # Generate random color
        bg_color = (random.randint(100, 200), random.randint(100, 200), random.randint(150, 255))
    
    # Create image
    img = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(img)
    
    # Try to use a default font, fallback to basic if not available
    try:
        font_size = min(width // 20, height // 8, 36)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        try:
            font_size = min(width // 25, height // 10, 30)
            font = ImageFont.load_default()
        except:
            font = None
    
    # Calculate text position
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    else:
        text_width = len(text) * 10
        text_height = 14
    
    text_x = (width - text_width) // 2
    text_y = (height - text_height) // 2
    
    # Draw text
    text_color = (255, 255, 255) if sum(bg_color) < 400 else (0, 0, 0)
    draw.text((text_x, text_y), text, fill=text_color, font=font)
    
    # Save image
    img.save(filename, 'JPEG', quality=85)
    print(f"Created: {filename}")

def main():
    # Load the fake data
    with open('fake_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Create directories if they don't exist
    os.makedirs('public/groups/banners', exist_ok=True)
    os.makedirs('public/products/banners', exist_ok=True)
    
    print("Generating group banner images...")
    # Generate group banners (1200x400)
    for group in data['groups']:
        banner_path = group['banner']
        filename = f"public/{banner_path}"
        group_name = group['name']
        create_placeholder_image(1200, 400, group_name, filename)
    
    print("\nGenerating product banner images...")
    # Generate product banners (800x320) 
    for product in data['products']:
        banner_path = product['banner']
        filename = f"public/{banner_path}"
        product_name = product['name']
        create_placeholder_image(800, 320, product_name, filename)
    
    print(f"\nCompleted! Generated {len(data['groups'])} group banners and {len(data['products'])} product banners.")

if __name__ == "__main__":
    main()
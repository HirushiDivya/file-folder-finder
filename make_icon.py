from PIL import Image, ImageDraw

# Base high-resolution canvas (256x256)
size = 256
img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Rounded dark-blue badge background
draw.rounded_rectangle(
    [12, 12, size - 12, size - 12],
    radius=52,
    fill=(15, 23, 42, 255),
    outline=(59, 130, 246, 255),
    width=8,
)

# Folder shape in warm amber/gold
draw.rounded_rectangle(
    [52, 74, 118, 102],
    radius=10,
    fill=(245, 158, 11, 255),
)
draw.rounded_rectangle(
    [52, 92, 186, 178],
    radius=18,
    fill=(251, 191, 36, 255),
)

# Magnifying glass lens (bottom-right)
lens_center = (156, 154)
lens_radius = 40

# Handle
draw.line(
    [184, 182, 214, 212],
    fill=(248, 250, 252, 255),
    width=16,
)
draw.ellipse(
    [204, 202, 224, 222],
    fill=(248, 250, 252, 255),
)

# Outer ring & inner glass
draw.ellipse(
    [
        lens_center[0] - lens_radius,
        lens_center[1] - lens_radius,
        lens_center[0] + lens_radius,
        lens_center[1] + lens_radius,
    ],
    fill=(30, 64, 175, 235),
    outline=(96, 165, 250, 255),
    width=12,
)

# Subtle highlight inside glass
draw.arc(
    [
        lens_center[0] - 24,
        lens_center[1] - 24,
        lens_center[0] + 24,
        lens_center[1] + 24,
    ],
    start=200,
    end=310,
    fill=(224, 242, 254, 255),
    width=5,
)

# Save as multi-resolution .ico
icon_sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
img.save("app_icon.ico", format="ICO", sizes=icon_sizes)
print("Saved app_icon.ico successfully.")
# from PIL import Image, ImageDraw, ImageFont
# import os

# # -------------------------------
# # 1️⃣ Folders
# # -------------------------------
# INPUT_FOLDER = "images"
# OUTPUT_FOLDER = "output"
# os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# # -------------------------------
# # 2️⃣ Text content
# # -------------------------------
# text_lines = [
#     "Create your shop on Weblefy.com",
#     "Easy • Less Costs • Double Sales"
# ]

# # -------------------------------
# # 3️⃣ Colors
# # -------------------------------
# TEXT_COLOR = (0, 198, 167)   # #00c6a7
# SHADOW_COLOR = (0, 0, 0)     # black shadow
# BOX_COLOR = (0, 0, 0, 180)   # semi-transparent black

# # -------------------------------
# # 4️⃣ Helper to fit font
# # -------------------------------
# def fit_font(draw, text, image_width, max_font_size):
#     """Return a font that fits within 90% of image width."""
#     font_size = max_font_size
#     FONT_PATH = "C:\\Windows\\Fonts\\arial.ttf"  # Windows default
#     font = ImageFont.truetype(FONT_PATH, font_size)
#     text_width = draw.textbbox((0,0), text, font=font)[2]
#     while text_width > image_width * 0.9 and font_size > 10:
#         font_size -= 2
#         font = ImageFont.truetype(FONT_PATH, font_size)
#         text_width = draw.textbbox((0,0), text, font=font)[2]
#     return font

# # -------------------------------
# # 5️⃣ Process images
# # -------------------------------
# for filename in os.listdir(INPUT_FOLDER):
#     if filename.lower().endswith((".png", ".jpg", ".jpeg")):
#         img_path = os.path.join(INPUT_FOLDER, filename)
#         img = Image.open(img_path).convert("RGBA")
#         draw = ImageDraw.Draw(img)
#         width, height = img.size

#         y_text = 50  # starting y position

#         for i, line in enumerate(text_lines):
#             max_size = 120 if i == 0 else 80
#             font = fit_font(draw, line, width, max_size)
            
#             bbox = draw.textbbox((0, 0), line, font=font)
#             text_width = bbox[2] - bbox[0]
#             text_height = bbox[3] - bbox[1]
#             x = (width - text_width) / 2  # center horizontally

#             # Background box
#             padding = int(text_height * 0.3)
#             draw.rectangle(
#                 [(x - padding, y_text - padding),
#                  (x + text_width + padding, y_text + text_height + padding)],
#                 fill=BOX_COLOR
#             )

#             # Shadow
#             draw.text((x + 6, y_text + 6), line, font=font, fill=SHADOW_COLOR)

#             # Main text
#             draw.text((x, y_text), line, font=font, fill=TEXT_COLOR)

#             y_text += text_height + 40  # spacing

#         # Save output
#         base_name, ext = os.path.splitext(filename)
#         output_path = os.path.join(OUTPUT_FOLDER, base_name + ext.lower())
#         if ext.lower() in [".jpg", ".jpeg"]:
#             img = img.convert("RGB")
#         img.save(output_path)

# print("✅ Done! All images processed with dynamically scaled text.")



from PIL import Image, ImageDraw, ImageFont
import os
import subprocess

# -------------------------------
# Folders
# -------------------------------
INPUT_FOLDER = "images"
FRAME_FOLDER = "frames"
OUTPUT_FOLDER = "output"
os.makedirs(FRAME_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# -------------------------------
# Text content
# -------------------------------
text_lines = [
    "Create your shop on Weblefy.com",
    "Easy • Less Costs • Double Sales"
]

# -------------------------------
# Colors
# -------------------------------
TEXT_COLOR = (0, 198, 167)
SHADOW_COLOR = (0, 0, 0)
BOX_COLOR = (0, 0, 0, 180)

# -------------------------------
# Font helper
# -------------------------------
def fit_font(draw, text, image_width, max_font_size):
    font_size = max_font_size
    FONT_PATH = "C:\\Windows\\Fonts\\arial.ttf"
    font = ImageFont.truetype(FONT_PATH, font_size)
    text_width = draw.textbbox((0,0), text, font=font)[2]
    while text_width > image_width * 0.9 and font_size > 10:
        font_size -= 2
        font = ImageFont.truetype(FONT_PATH, font_size)
        text_width = draw.textbbox((0,0), text, font=font)[2]
    return font

# -------------------------------
# Video parameters
# -------------------------------
fps = 24
duration_seconds = 2
total_frames = fps * duration_seconds

# -------------------------------
# Process each image individually
# -------------------------------
for filename in os.listdir(INPUT_FOLDER):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        img_path = os.path.join(INPUT_FOLDER, filename)
        base_img = Image.open(img_path).convert("RGBA")
        width, height = base_img.size

        frame_counter = 0
        FRAME_FOLDER_IMG = os.path.join(FRAME_FOLDER, "temp_frames")
        os.makedirs(FRAME_FOLDER_IMG, exist_ok=True)

        # Generate frames for this image
        for frame_number in range(total_frames):
            img = base_img.copy()
            draw = ImageDraw.Draw(img)
            y_text = 50
            alpha = int(255 * (frame_number+1) / total_frames)  # fade-in

            for i, line in enumerate(text_lines):
                max_size = 120 if i == 0 else 80
                font = fit_font(draw, line, width, max_size)
                bbox = draw.textbbox((0,0), line, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (width - text_width)/2
                padding = int(text_height*0.3)

                draw.rectangle(
                    [(x-padding, y_text-padding),
                     (x+text_width+padding, y_text+text_height+padding)],
                    fill=BOX_COLOR
                )
                draw.text((x+6, y_text+6), line, font=font, fill=SHADOW_COLOR+(alpha,))
                draw.text((x, y_text), line, font=font, fill=TEXT_COLOR+(alpha,))
                y_text += text_height + 40

            # Save frame
            frame_path = os.path.join(FRAME_FOLDER_IMG, f"frame_{frame_counter:05d}.png")
            img.convert("RGB").save(frame_path)
            frame_counter += 1

        # Output video for this image
        output_video = os.path.join(OUTPUT_FOLDER, f"{os.path.splitext(filename)[0]}.mp4")
        ffmpeg_command = [
            "ffmpeg",
            "-y",
            "-framerate", str(fps),
            "-i", os.path.join(FRAME_FOLDER_IMG, "frame_%05d.png"),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-r", str(fps),
            output_video
        ]
        subprocess.run(ffmpeg_command)

        # Clear temp frames
        for f in os.listdir(FRAME_FOLDER_IMG):
            os.remove(os.path.join(FRAME_FOLDER_IMG, f))

print("✅ Done! MP4 videos created for each image.")
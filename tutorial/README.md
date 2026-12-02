#  Badge Logo Setup

This device has a screen resolution of 39 pixels wide by 26 pixels tall. For best results when displaying an image use the native resolution of 39px x 26px. Larger images will be cropped to fit, starting in the upper right corner. 

## Create the Image 

## Figma
 1. Create a new artboard with the following dimensions:
   - **Width:** 39px  
   - **Height:** 26px  

2. Use the following Export settings:
   - **Format:** PNG
   - **Color Mode:** S-RGB  

3. Save the file as:
```
logo.png
```

---

## Apple Photos

1. Go to **File → Export → Export 1 photo

2. Use the following Export settings:
   - **Photo Kind:** PNG
   - **Color Mode:** sRGB  
   - **Size:** Custom  
   - **Max Dimesino:** 39px  

3. Save the file as:
```
logo.png
```

---


## Photoshop
 1. Create a new file with the following dimensions:
   - **Width:** 39px  
   - **Height:** 26px  

2. Set the image mode:
   - Go to **Image → Mode**
   - Choose **Grayscale** (recommended for better results)  
   - Alternatively, you can use **Bitmap**

3. Go to **File → Export → Save for Web**

4. Use the following Export settings:
   - **Format:** PNG-8  
   - **Color Mode:** Grayscale  
   - **Dither:** None  
   - **Colors:** 2  This can be set as other settings if you want more grayscaling

5. Save the file as:
   ```
   logo.png
   ```

---

## Add to Device

Place the exported file in:
```
/system/apps/logo/logo.png
```

---

## Test in Thonny

Use the following Python code to display the image:

```python
from picovector import image, vec2

img = image.load("/system/apps/logo/logo.png")

screen.pen = color.black
screen.clear()

screen.blit(img, vec2(0, 0))

badgeware.display.update()
```

---

## Notes

- Device will auto-convert images to grayscale
- Grayscale mode generally produces cleaner results than bitmap.
- Keeping colors limited to 2 ensures compatibility and proper rendering.
- If the image doesn’t display correctly, double-check export settings and file path.

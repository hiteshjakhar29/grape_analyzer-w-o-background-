# 📖 Grape Analyzer - User Guide

## 🎯 Quick Start (3 Steps!)

### Step 1: Install
```bash
# Mac/Linux:
pip install -r requirements.txt

# Windows:
pip install -r requirements.txt
```

### Step 2: Launch
```bash
# Mac/Linux:
./start_gui.sh

# OR directly:
python app.py

# Windows:
start_gui.bat
```

### Step 3: Use!
Open browser at: `http://localhost:7860`

---

## 🖥️ Using the GUI

### Main Interface

```
┌─────────────────────────────────────────────────────────┐
│  🍇 Grape Image Analyzer                                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  [Upload Image]       [Preview Tabs]                   │
│                       • Summary                         │
│  ⚙️ Parameters:        • Original                       │
│  • Hue: [20-50]       • Threshold                      │
│  • Sat: [40-255]      • Binary                         │
│  • Min Area: 1000     • Detected ✅                    │
│                                                         │
│  [🚀 Process Image]                                    │
│                                                         │
│  [💾 Download CSV]                                     │
└─────────────────────────────────────────────────────────┘
```

### Workflow

1. **Upload Image**
   - Click "Upload Grape Image" area
   - Drag & drop OR browse for file
   - Supports: JPG, PNG

2. **Adjust Parameters** (optional)
   - **Hue Min/Max:** Color range for grapes
   - **Saturation Min:** Excludes faded/white areas
   - **Min Area:** Minimum grape size
   - **Min Circularity:** Shape filter (0=any, 1=perfect circle)
   - **Exclude Edge:** Remove grapes touching edges

3. **Process**
   - Click "🚀 Process Image" button
   - Wait for processing (~2-5 seconds)
   - Results appear automatically

4. **Review Results**
   - Click "📊 Summary" tab for statistics
   - Click "✅ Detected" tab to see detected grapes
   - Check other tabs for processing stages

5. **Download CSV**
   - Click download button under "💾 Download Results"
   - File saves as `results.csv`
   - ImageJ-compatible format

---

## ⚙️ Parameter Guide

### When to Adjust Parameters

**Default values work for 90% of images!** Only adjust if:
- Not detecting all grapes
- Detecting too many false objects
- Different grape color than yellow-green

### Parameter Details

#### **Hue Min/Max (Color Range)**
- **Default:** 20-50 (yellow-green)
- **Darker grapes:** 25-60
- **Very green grapes:** 30-70
- **How to find:** Look at grape color, adjust until threshold shows grapes as white

#### **Saturation Min (Color Intensity)**
- **Default:** 40
- **Faded grapes:** Lower to 30
- **Vibrant grapes:** Raise to 50-60
- **Purpose:** Excludes white background and plastic

#### **Brightness Min**
- **Default:** 40
- **Dark images:** Lower to 20-30
- **Bright images:** Keep at 40-50

#### **Min Area (Size Filter)**
- **Default:** 1000 pixels
- **Missing small grapes:** Lower to 500
- **Too many false detections:** Raise to 2000-3000
- **Purpose:** Filters out noise and small specs

#### **Min Circularity (Shape Filter)**
- **Default:** 0.0 (no filter)
- **Many false detections:** Raise to 0.2-0.3
- **Perfect circular grapes:** Can use 0.5
- **Note:** Grapes are naturally elongated, so 0.0-0.2 works best

#### **Exclude Edge Grapes**
- **Default:** Unchecked (keeps all)
- **Check if:** Grapes at edges are cut off/partial
- **Uncheck if:** All grapes are visible completely

---

## 📊 Understanding Results

### Summary Tab

Shows key statistics:
```
✅ DETECTION RESULTS:
   • Total Grapes Detected: 36
   • Average Area: 18,074 pixels²
   • Average Circularity: 0.633

🎨 COLOR ANALYSIS:
   • Hue: 35.2° (Yellow-Green)
   • Saturation: 145.8
   • Brightness: 128.5

📊 OUTPUT:
   • CSV Format: ImageJ Compatible
   • Total Rows: 324 (36 grapes × 9 rows)
```

### CSV File Structure

**9 rows per grape:**

| Row | Measurement | Description |
|-----|-------------|-------------|
| 1 | Red | Red channel statistics |
| 2 | Green | Green channel statistics |
| 3 | Blue | Blue channel statistics |
| 4 | L* | Lightness (0-100) |
| 5 | a* | Green-Red axis (-128 to 127) |
| 6 | b* | Blue-Yellow axis (-128 to 127) |
| 7 | Hue | Color hue (0-180°) |
| 8 | Saturation | Color saturation (0-255) |
| 9 | Brightness | Brightness/Value (0-255) |

**Each row contains:**
- Label, Area, Mean, StdDev, Mode, Min, Max, MinThr, MaxThr

---

## 💡 Tips & Tricks

### Getting Best Results

1. **Good Lighting**
   - Use consistent, even lighting
   - Avoid shadows on grapes
   - Natural daylight works best

2. **Clean Background**
   - White or black backgrounds work best
   - Avoid colorful backgrounds
   - Keep background consistent

3. **Image Quality**
   - Use high resolution (>1000px)
   - Avoid blurry images
   - JPG or PNG format

4. **Grape Placement**
   - Spread grapes apart (not touching)
   - Lay flat on surface
   - Include ruler for scale (optional)

### Troubleshooting

**Problem: No grapes detected**
- ✅ Check if image uploaded correctly
- ✅ Lower Min Area to 500
- ✅ Adjust Hue range (try 15-65)
- ✅ Check Threshold tab - grapes should appear white

**Problem: Too many false detections**
- ✅ Increase Min Area to 2000+
- ✅ Increase Min Circularity to 0.2
- ✅ Check Threshold tab - only grapes should be white

**Problem: Missing some grapes**
- ✅ Lower Min Area
- ✅ Set Min Circularity to 0.0
- ✅ Uncheck "Exclude Edge Grapes"
- ✅ Expand Hue range slightly

**Problem: CSV won't download**
- ✅ Make sure processing completed
- ✅ Check Summary tab shows detected grapes
- ✅ Try processing again

---

## 📁 Working with Results

### Opening CSV in Different Programs

**Excel:**
1. Open Excel
2. File → Open → Select `results.csv`
3. Data imports automatically

**ImageJ:**
1. Open ImageJ
2. File → Open → Select `results.csv`
3. Results window appears

**Python:**
```python
import pandas as pd
df = pd.read_csv('results.csv')
print(df.head())
```

**R:**
```r
data <- read.csv('results.csv')
head(data)
```

### Analyzing Multiple Images

**For batch processing:**
1. Process first image
2. Download CSV as `image1.csv`
3. Process second image
4. Download CSV as `image2.csv`
5. Combine CSVs in Excel or Python

**Python example:**
```python
import pandas as pd
import glob

# Read all CSV files
files = glob.glob('*.csv')
dfs = [pd.read_csv(f) for f in files]

# Combine
combined = pd.concat(dfs, ignore_index=True)
combined.to_csv('all_results.csv', index=False)
```

---

## 🆘 Getting Help

### Common Issues

1. **"ModuleNotFoundError"**
   - Run: `pip install -r requirements.txt`

2. **"Address already in use"**
   - Port 7860 is busy
   - Close other Gradio apps
   - Or edit `app.py` and change port to 7861

3. **"Cannot import name..."**
   - Make sure `imagej_processor.py` is in same folder
   - Check all files are present

4. **Slow processing**
   - Large images take longer
   - Resize images to ~2000px max
   - Close other applications

### Support Resources

- README.md - Installation guide
- config.yaml - Parameter reference
- QA_TEST_REPORT.md - Testing details

---

## 🎓 Advanced Usage

### Custom Parameters in Code

Edit `app.py` to change defaults:

```python
# Line ~235
hue_min = gr.Slider(0, 180, value=20, ...)  # Change value=20
hue_max = gr.Slider(0, 180, value=50, ...)  # Change value=50
```

### Processing Stages

View intermediate steps:
1. **Original:** Input image
2. **Threshold:** Color filtering applied
3. **Binary:** Black & white conversion
4. **Detected:** Final result with grape outlines

### Batch Processing

For 800+ images, consider using Python script:

```python
from imagej_processor import ImageJProcessor
import glob

for img_path in glob.glob('images/*.jpg'):
    proc = ImageJProcessor(img_path)
    proc.remove_grid_lines()
    proc.color_threshold(hue_range=(20,50))
    proc.make_binary()
    # ... rest of processing
```

---

**Need more help? Check README.md or review test results!** 🍇


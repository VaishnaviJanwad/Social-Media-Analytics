SOCIAL MEDIA ANALYTICS DASHBOARD — BLACK / PURPLE STYLE

This version uses the supplied app.py and dataset, with a separate CSS file
styled to resemble the dark dashboard reference image.

FILES
- app.py: Streamlit dashboard
- style_dark.css: black/purple reference-inspired theme
- social_media_data.csv: supplied sample dataset
- generate_data.py: regenerate the sample dataset
- requirements.txt: Python dependencies

RUN ON WINDOWS
1. Extract this folder.
2. Open a terminal in this folder.
3. Install packages:
   pip install -r requirements.txt
4. Run:
   streamlit run app.py

Keep app.py, style_dark.css, and social_media_data.csv in the same folder.
The dashboard also uses Plotly's dark template so chart interiors are dark.

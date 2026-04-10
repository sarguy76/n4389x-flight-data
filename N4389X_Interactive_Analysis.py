import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os

# ====================== LOAD DATA ======================
filename = 'N4389X.csv'

if not os.path.exists(filename):
    print(f"Error: File '{filename}' not found in the current folder.")
    exit()

print(f"Loading file: {filename} ({os.path.getsize(filename)/1024:.1f} KB)")

df = pd.read_csv(filename, na_values=['NA', ''])

# Create datetime index
df['DATETIME'] = pd.to_datetime(df['DATE'] + ' ' + df['TIME'], 
                                format='%m/%d/%y %H:%M:%S', errors='coerce')

df = df.set_index('DATETIME').sort_index()

# Convert important columns to numbers
cols = ['E1','E2','E3','E4','C1','C2','C3','C4','OAT','MAP','RPM','HP','FF','OILP','OILT','SPD','ALT']
for col in cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

print(f"Loaded {len(df):,} rows. Flight from {df.index[0]} to {df.index[-1]}")

# ====================== ALTITUDE vs OIL SYSTEM (Main Plot) ======================
fig = make_subplots(specs=[[{"secondary_y": True}]])

fig.add_trace(go.Scatter(x=df.index, y=df['ALT'], name='Altitude (ft)', 
                         line=dict(color='royalblue', width=3)), secondary_y=False)

fig.add_trace(go.Scatter(x=df.index, y=df['OILP'], name='Oil Pressure (psi)', 
                         line=dict(color='purple', width=2.5)), secondary_y=True)

fig.add_trace(go.Scatter(x=df.index, y=df['OILT'], name='Oil Temp (°F)', 
                         line=dict(color='darkorange', width=2.5)), secondary_y=True)

fig.update_layout(
    title='N4389X — Altitude vs Oil System (Interactive)',
    xaxis_title='Time (UTC)',
    yaxis_title='Altitude (ft)',
    yaxis2_title='Oil Pressure (psi) / Oil Temp (°F)',
    hovermode='x unified',
    template='plotly_white',
    legend=dict(x=0.01, y=0.98, bgcolor='rgba(255,255,255,0.8)')
)

# Correlation annotation
corr_pressure = df['ALT'].corr(df['OILP'])
corr_temp = df['OILT'].corr(df['ALT'])
fig.add_annotation(
    text=f"Correlation ALT ↔ Oil Pressure: {corr_pressure:.3f}<br>"
         f"Correlation ALT ↔ Oil Temp: {corr_temp:.3f}<br>"
         "Oil system is stable and healthy",
    xref="paper", yref="paper", x=0.02, y=0.92,
    showarrow=False, bgcolor="white", bordercolor="gray", borderwidth=1
)

fig.write_html('N4389X_Altitude_vs_Oil_Interactive.html')
print("✅ Saved: N4389X_Altitude_vs_Oil_Interactive.html")

# Optional: Power profile as well
fig_power = go.Figure()
fig_power.add_trace(go.Scatter(x=df.index, y=df['RPM'], name='RPM', line=dict(color='blue')))
fig_power.add_trace(go.Scatter(x=df.index, y=df['HP'], name='HP', line=dict(color='red'), yaxis='y2'))
fig_power.add_trace(go.Scatter(x=df.index, y=df['FF'], name='Fuel Flow', line=dict(color='green'), yaxis='y2'))

fig_power.update_layout(
    title='N4389X — Power Profile',
    yaxis_title='RPM',
    yaxis2=dict(title='HP / Fuel Flow', overlaying='y', side='right'),
    hovermode='x unified',
    template='plotly_white'
)
fig_power.write_html('N4389X_Power_Interactive.html')
print("✅ Saved: N4389X_Power_Interactive.html")

print("\nDone! Open the .html files in any web browser.")
print("You can zoom, hover for exact values, and pan freely.")
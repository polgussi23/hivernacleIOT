import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# 1. Carregar les dades del CSV exportat de Cloudflare
df = pd.read_csv('D:\GEINF\TFG\GitHub HivernacleIOT\docs\export.csv')
df['data_hora'] = pd.to_datetime(df['data_hora'])

# 2. Configurar la figura i el primer eix Y (Temperatura)
fig, ax1 = plt.subplots(figsize=(10, 5), dpi=300)

color_temp = '#e74c3c' # Vermell per la temperatura
ax1.set_xlabel('Temps (Data i Hora)', fontsize=11, fontweight='bold', labelpad=10)
ax1.set_ylabel('Temperatura (°C)', color=color_temp, fontsize=11, fontweight='bold')
line1 = ax1.plot(df['data_hora'], df['temp'], color=color_temp, linewidth=2, label='Temperatura Real')
ax1.tick_params(axis='y', labelcolor=color_temp)
ax1.set_ylim(10, 35) # Ajusta els valors segons les teves dades reals

# 3. Crear el segon eix Y (Potència Actuadors) compartint el mateix eix X
ax2 = ax1.twinx()  
color_actuadors = '#2980b9' # Blau per la potència

# Com que mai funcionen alhora, podem graficar el Calefactor i els Ventiladors
line2 = ax2.plot(df['data_hora'], df['pid_heater'], color='#e67e22', linestyle='--', linewidth=1.5, label='Potència Calefactor (%)')
line3 = ax2.plot(df['data_hora'], df['pid_fan'], color='#3498db', linestyle=':', linewidth=1.5, label='Potència Ventilador (%)')

ax2.set_ylabel('Potència de l\'Actuador (%)', color=color_actuadors, fontsize=11, fontweight='bold')
ax2.tick_params(axis='y', labelcolor=color_actuadors)
ax2.set_ylim(-5, 105) # Rang del 0% al 100% amb una mica de marge visual

# 4. Format de l'eix X (Dates i hores lloguables)
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m %H:%M'))
fig.autofmt_xdate() # Inclina les dates perquè no se superposin

# 5. Afegir la llegenda unificada
lines = line1 + line2 + line3
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper left', frameon=True, shadow=True)

# 6. Estètica final de la quadrícula
ax1.grid(True, linestyle='--', alpha=0.5)
plt.title('Validació Dinàmica del Control Climàtic PID (24 hores d\'estrès)', fontsize=13, fontweight='bold', pad=15)

# Guardar la imatge en alta definició per al LaTeX
plt.tight_layout()
plt.savefig('D:\GEINF\TFG\GitHub HivernacleIOT\docs\grafic_validacio.png', bbox_inches='tight')
print("Gràfic generat correctament com a 'grafic_validacio.png'")
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from config import *

ORDRE_JOURS = ("J0", "J9", "J18")          # ordre chronologique de référence
REF = {"r": 40.0, "g": 32.5, "b": 27.5}    # références caucasiennes (%)

def build_rgb_population_graph(df_color, jours=ORDRE_JOURS, y_range=(20, 50),
                               label_angle=90, label_y=-0.09):
    """
    Graphique de colorimétrie (% R/V/B) par patient et par jour.

    jours   : jours à afficher, ex. ("J0", "J9") puis ("J0", "J9", "J18").
              L'ordre d'affichage est toujours chronologique, quel que soit
              l'ordre des lignes du DataFrame.
    y_range : axe Y fixe, pour que les graphiques J0+J9 et J0+J9+J18 restent comparables.
    label_angle : orientation du patient_id sous l'axe (90 = vertical, lu de haut en bas ;
                  -90 = vertical, lu de bas en haut ; 0 = horizontal).
    label_y : position verticale du patient_id (en fraction de la zone du graphique,
              plus négatif = plus bas).
    """
    df = df_color.copy()

    # 1) normaliser "jour" (espaces, casse) et refuser les valeurs inconnues :
    #    c'est ce qui rendait le tri silencieusement inopérant (clé NaN)
    df["jour"] = df["jour"].astype(str).str.strip().str.upper()
    inconnus = sorted(set(df["jour"]) - set(ORDRE_JOURS))
    if inconnus:
        raise ValueError(f"Valeurs de 'jour' inattendues : {inconnus}")
    jours = [j.strip().upper() for j in jours]
    jours = [j for j in ORDRE_JOURS if j in jours]          # ordre chronologique forcé

    # 2) pourcentages RGB
    total = df["r"] + df["g"] + df["b"]
    for c in "rgb":
        df[f"{c}_pct"] = df[c] / total * 100
    df = df[df["jour"].isin(jours)]
    # s'il y a des doublons patient/jour, on moyenne (au lieu de tracer deux points)
    df = df.groupby(["patient_id", "jour"], as_index=False)[["r_pct", "g_pct", "b_pct"]].mean()
    idx = df.set_index(["patient_id", "jour"])

    # 3) grille complète patient x jour : positions stables, trous si mesure absente
    keys, ticktext, vals, groups = [], [], {c: [] for c in "rgb"}, []
    for i, patient in enumerate(sorted(df["patient_id"].unique())):
        if i > 0:                                            # séparateur entre patients
            keys.append(f"__gap{i}")
            ticktext.append("")
            for c in "rgb":
                vals[c].append(None)
        gk = []
        for j in jours:
            key = f"{patient}|{j}"
            keys.append(key)
            ticktext.append(j)
            gk.append(key)
            for c in "rgb":
                vals[c].append(idx.loc[(patient, j), f"{c}_pct"] if (patient, j) in idx.index else None)
        groups.append((patient, gk))

    fig = go.Figure()
    for c, nom, couleur in (("r", "Rouge", "red"), ("g", "Vert", "darkgreen"), ("b", "Bleu", "royalblue")):
        fig.add_trace(go.Scatter(x=keys, y=vals[c], mode="lines+markers", name=nom,
                                 line=dict(color=couleur, width=3), connectgaps=False))

    for c, couleur, txt in (("r", "red", "R"), ("g", "green", "G"), ("b", "blue", "B")):
        fig.add_hline(y=REF[c], line_color=couleur, opacity=0.2, line_width=10, annotation_text=txt)

    # patient_id complet, centré sous ses jours, orienté à la verticale
    for patient, gk in groups:
        fig.add_annotation(x=gk[len(gk) // 2], y=label_y, xref="x", yref="paper",
                           xanchor="center", yanchor="top", text=patient,
                           textangle=label_angle, showarrow=False)

    fig.update_layout(
        title=f"Colorimétrie ({' · '.join(jours)})", height=500,
        yaxis=dict(title="% RGB", ticksuffix="%", range=list(y_range)),
        xaxis=dict(type="category", categoryorder="array", categoryarray=keys,
                   tickmode="array", tickvals=keys, ticktext=ticktext),
        legend=dict(orientation="h", y=1.02, yanchor="bottom"),
        margin=dict(b=200),
    )
    return fig
        
def build_deformation_bar_chart(
    df,
    metric
):

    pivot = df.pivot_table(  index="patient_id", columns="jour", values=metric, aggfunc="mean" )

    # assure l'ordre des colonnes
    jours = ["J0", "J9", "J18"]
    for jour in jours:
        if jour not in pivot.columns:
            pivot[jour] = None

    pivot = pivot[jours]
    fig = go.Figure()
    fig.add_trace( go.Bar( name="J0", x=pivot.index, y=pivot["J0"], marker_color="#f7c1bd" ) )
    fig.add_trace( go.Bar( name="J9", x=pivot.index, y=pivot["J9"], marker_color="#fde3d7" ) )
    fig.add_trace( go.Bar( name="J18", x=pivot.index, y=pivot["J18"], marker_color="#8dd974" ) )

    fig.update_layout(
        title="Déformation",
        barmode="group",
        xaxis_title="Patient",
        yaxis_title="Variation (%)",
        legend_title="Jour",
        height=300
    )

    return fig    
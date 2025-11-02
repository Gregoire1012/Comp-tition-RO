from flask import Flask, render_template, request, redirect
import pandas as pd
from utils.calculs import calculs_pert
import plotly.graph_objs as go
import plotly
import json

app = Flask(__name__)
df_global = pd.DataFrame(columns=['Nom', 'Durée', 'Prédécesseurs'])


@app.route('/', methods=['GET', 'POST'])
def index():
    global df_global

    # ---- AJOUT OU MODIFICATION ----
    if request.method == 'POST':
        nom = request.form['nom']
        duree = int(request.form['duree'])
        predecesseurs = request.form['predecesseurs']
        predecesseurs = [t.strip() for t in predecesseurs.split(',') if t.strip()]

        # Supprimer si le nom existe déjà (modification)
        df_global = df_global[df_global['Nom'] != nom]

        # Ajouter la nouvelle tâche
        df_global = pd.concat([df_global, pd.DataFrame([{
            'Nom': nom,
            'Durée': duree,
            'Prédécesseurs': predecesseurs
        }])], ignore_index=True)

    # ---- MODE MODIFICATION ----
    edit_nom = request.args.get("edit")
    task_to_edit = None
    if edit_nom:
        task_to_edit = df_global[df_global["Nom"] == edit_nom].to_dict(orient="records")[0]
        # Transformer la liste ['A','B'] → "A, B" pour l'affichage dans l'input
        if isinstance(task_to_edit['Prédécesseurs'], list):
            task_to_edit['Prédécesseurs'] = ', '.join(task_to_edit['Prédécesseurs'])

    # ---- CALCULS ET GANTT ----
    if not df_global.empty:
        df = calculs_pert(df_global.copy())

        # Préparation pour affichage HTML dans le tableau
        df_display = df.copy()
        df_display['Prédécesseurs'] = df_display['Prédécesseurs'].apply(
            lambda x: ', '.join(x) if isinstance(x, list) and x else ''
        )
        df_display['Successeurs'] = df_display['Successeurs'].apply(
            lambda x: ', '.join(x) if isinstance(x, list) and x else ''
        )
        df_display['Marge libre'] = df_display['Marge libre'].round(2)

        # Création du diagramme de Gantt
        bars = []

        for i, row in df.iterrows():
            # Chemin au plus tard (orange clair)
            bars.append(go.Bar(
                x=[row['Durée']],
                y=[row['Nom']],
                orientation='h',
                base=row['Début au plus tard'],
                marker=dict(color='rgba(255,165,0,0.6)'),
                name='Au plus tard',
                hoverinfo='text',
                text=f"{row['Nom']} (tard)",
                width=0.4,
                offset=-0.2,
                showlegend=i == 0
            ))

        for i, row in df.iterrows():
            # Chemin au plus tôt (rouge si critique, bleu sinon)
            color = 'crimson' if row['Marge'] == 0 else 'skyblue'
            bars.append(go.Bar(
                x=[row['Durée']],
                y=[row['Nom']],
                orientation='h',
                base=row['Début au plus tôt'],
                marker=dict(color=color),
                name='Critique' if row['Marge'] == 0 else 'Au plus tôt',
                hoverinfo='text',
                text=f"{row['Nom']} (tôt)",
                width=0.4,
                offset=0.2,
                showlegend=i == 0
            ))

        layout = go.Layout(
           title=dict(
           text='Diagramme de Gantt – Superposition tôt/tard (tard au-dessus)',
           x=0.5,                # centrer le titre
           xanchor='center',
           font=dict(size=15)    # augmenter légèrement la taille
        ),
           barmode='overlay',
           xaxis=dict(
           title=dict(
              text='Jours',
              standoff=5   # <-- espace sous le titre
           ),
           side='top',
           showgrid=True,
           gridcolor='lightgray',
           gridwidth=1
        ),
           yaxis=dict(
        autorange='reversed',
        showgrid=True,
        gridcolor='lightgray',
        gridwidth=1
        ),
        height=500 + 40 * len(df),
        plot_bgcolor='#ffffff',
        legend=dict(orientation='h', y=-0.3),
        margin=dict(t=100, b=50, l=100, r=50)
        )

        gantt_json = json.dumps({'data': bars, 'layout': layout}, cls=plotly.utils.PlotlyJSONEncoder)

        return render_template('index.html',
                               df=df_display.to_dict(orient='records'),
                               plot=gantt_json,
                               task_to_edit=task_to_edit)

    return render_template('index.html', df=None, plot=None, task_to_edit=task_to_edit)


@app.route('/delete/<nom>')
def delete_task(nom):
    global df_global
    df_global = df_global[df_global['Nom'] != nom]
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)

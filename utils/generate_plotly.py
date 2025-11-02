import plotly.figure_factory as ff
import datetime

def create_plotly_gantt(df):
    tasks = []
    base_date = datetime.datetime(2023, 1, 1)

    for _, row in df.iterrows():
        tasks.append(dict(
            Task=row['Nom'],
            Start=base_date + datetime.timedelta(days=row['Début au plus tôt']),
            Finish=base_date + datetime.timedelta(days=row['Fin au plus tôt']),
            Critical=row['Marge'] == 0
        ))

    colors = {'True': 'rgb(255,0,0)', 'False': 'rgb(0,128,255)'}
    for t in tasks:
        t['Color'] = colors[str(t['Critical'])]

    fig = ff.create_gantt(
        tasks,
        index_col='Critical',
        show_colorbar=True,
        group_tasks=True,
        title="Diagramme de Gantt - Chemin critique en rouge",
        bar_width=0.3
    )

    fig.update_layout(xaxis_title='Date', yaxis_title='Tâches')

    fig.write_html("static/plotly_gantt.html")

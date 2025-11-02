import pandas as pd

def calculs_pert(df):
    # Nettoyage des prédécesseurs
    df['Prédécesseurs'] = df['Prédécesseurs'].fillna('').apply(
        lambda x: [t.strip() for t in x] if isinstance(x, list) else []
    )
    df['Successeurs'] = [[] for _ in df.index]

    # Mapping noms → indices
    id_map = {name: i for i, name in enumerate(df['Nom'])}

    # Construction des successeurs
    for i, preds in enumerate(df['Prédécesseurs']):
        for pred in preds:
            if pred in id_map:
                df.at[id_map[pred], 'Successeurs'].append(df.at[i, 'Nom'])

    # Ordre topologique
    visited, order = set(), []

    def visit(nom):
        if nom in visited:
            return
        visited.add(nom)
        preds = df[df['Nom'] == nom]['Prédécesseurs'].values
        if len(preds) == 0:
            return
        for pred in preds[0]:
            visit(pred)
        order.append(nom)

    for nom in df['Nom']:
        visit(nom)

    # Dates au plus tôt
    df['Début au plus tôt'] = 0
    df['Fin au plus tôt'] = 0
    for nom in order:
        i = df[df['Nom'] == nom].index[0]
        preds = df.at[i, 'Prédécesseurs']
        if preds:
            pred_rows = df[df['Nom'].isin(preds)]
            if not pred_rows.empty:
                max_fin_pred = max(pred_rows['Début au plus tôt'] + pred_rows['Durée'])
                df.at[i, 'Début au plus tôt'] = max_fin_pred
        df.at[i, 'Fin au plus tôt'] = df.at[i, 'Début au plus tôt'] + df.at[i, 'Durée']

    # Dates au plus tard
    df['Fin au plus tard'] = df['Fin au plus tôt'].max()
    df['Début au plus tard'] = df['Fin au plus tard'] - df['Durée']

    for nom in reversed(order):
        i = df[df['Nom'] == nom].index[0]
        succs = df.at[i, 'Successeurs']
        if succs:
            succ_rows = df[df['Nom'].isin(succs)]
            if not succ_rows.empty:
                df.at[i, 'Fin au plus tard'] = min(succ_rows['Début au plus tard'])
        df.at[i, 'Début au plus tard'] = df.at[i, 'Fin au plus tard'] - df.at[i, 'Durée']

    # Marges
    df['Marge'] = df['Début au plus tard'] - df['Début au plus tôt']

    # Marge libre
    marge_libres = []
    for i, row in df.iterrows():
        succs = row['Successeurs']
        if succs:
            debs_succ = [df[df['Nom'] == s]['Début au plus tôt'].values[0] for s in succs]
            marge_libre = min(debs_succ) - row['Fin au plus tôt']
        else:
            marge_libre = row['Marge']
        marge_libres.append(marge_libre)

    df['Marge libre'] = marge_libres
    return df

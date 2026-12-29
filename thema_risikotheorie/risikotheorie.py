import pandas as pd
import numpy as np
import scipy as sp
import matplotlib.pyplot as plt

# Funktionen für später
def simulate_ES_gamma(alpha, a, scale, n_sims = 1_000_000):
    sims = sp.stats.gamma.rvs(a=a, scale=scale, size=n_sims, random_state=42)

    sims_ordered = sorted(sims, )

    index = int(n_sims * (1-alpha))

    subset = sims_ordered[-index:]

    return np.mean(subset)

def simulate_ES_norm(alpha, loc, scale, n_sims = 1_000_000):
    sims = sp.stats.norm.rvs(loc=loc, scale=scale, size=n_sims, random_state=42)
    sims_ordered = sorted(sims, )
    index = int(n_sims * (1-alpha))
    subset = sims_ordered[-index:]

    return np.mean(subset)

def simulate_ES_lognorm(alpha, s, scale, n_sims = 1_000_000):
    sims = sp.stats.lognorm.rvs(s=s, scale=scale, size=n_sims, random_state=42)
    sims_ordered = sorted(sims, )
    index = int(n_sims * (1-alpha))
    subset = sims_ordered[-index:]

    return np.mean(subset)

# Daten lesen

data = pd.read_csv("daten_vrl_one.csv", index_col=0).sort_values(by=["vnr", "behj"])
df = data[['vnr', 'einjahr', 'ausjahr', 'behj', 'bestand', 'betrag',]]

# Teilaufgabe 1
anzahl_vers = df[['behj', 'vnr']].groupby('behj').count()
bestand = df[['behj', 'bestand']].groupby('behj').sum() # wird nicht weiterverwendet
erkrankte = df[df['betrag']>0][['behj', 'vnr']].groupby('behj').nunique().rename(columns={'vnr': 'erkrankte'})

anzahl_daten = anzahl_vers.merge(bestand, on='behj', how='inner').merge(erkrankte, on='behj', how='inner')
anzahl_daten["wkeit"] = anzahl_daten['erkrankte'] / anzahl_daten['vnr']
anzahl_daten['E[K]'] = anzahl_daten["wkeit"] * anzahl_daten['vnr']
anzahl_daten['Var[K]'] = anzahl_daten["wkeit"] * (1 - anzahl_daten["wkeit"]) * anzahl_daten['vnr']


# Teilaufgabe 2
df_einzelleist = df[df['betrag']>0][['vnr', 'behj', 'betrag',]]

d_leist = df_einzelleist[['behj', 'betrag']].groupby('behj').agg(['mean', 'var', 'std']).rename(columns={'mean': 'E[X]', 'var':'Var[X]', 'std': 'sigma[X]'})
d_leist.columns = d_leist.columns.droplevel(0)


# Teilaufgabe 3
grunddaten = anzahl_daten.join(d_leist, on='behj')
grunddaten['E[S]'] = grunddaten['E[K]'] * grunddaten['E[X]']
grunddaten['Var[S]'] = grunddaten['Var[K]'] * grunddaten['E[X]']**2 + grunddaten['Var[X]'] * grunddaten['E[K]']
grunddaten['V[S]'] = grunddaten['Var[S]'] **0.5 / grunddaten['E[S]']

# Teilaufgabe 4
grunddaten['gamma'] = 1 /  grunddaten['V[S]']**2
grunddaten['mu'] = grunddaten['E[S]'] * grunddaten['V[S]']**2


# Teilaufgabe 5
grunddaten["gamma_VaR_95"] = grunddaten.apply(lambda row: sp.stats.gamma.ppf(0.95, a=row["gamma"], scale=row["mu"]), axis=1)
grunddaten["norm_VaR_95"] = grunddaten.apply(lambda row: sp.stats.norm.ppf(0.95, loc=row["E[S]"], scale=row["Var[S]"]**0.5), axis=1)
grunddaten["lognorm_VaR_95"] = grunddaten.apply(lambda row: sp.stats.lognorm.ppf(0.95,
                                                                                 s=np.sqrt(np.log(1+row['Var[S]']/(row['E[S]']**2))),
                                                                                 scale=np.exp(np.log(row['E[S]']) - np.log(1+row['Var[S]']/(row['E[S]']**2)) / 2)),
                                                                                axis=1)

grunddaten["gamma_ES_95"] = grunddaten.apply(lambda row: simulate_ES_gamma(alpha=0.95, a=row["gamma"], scale=row["mu"]), axis=1)
grunddaten["norm_ES_95"] = grunddaten.apply(lambda row: simulate_ES_norm(alpha=0.95, loc=row["E[S]"], scale=row["Var[S]"]**0.5), axis=1)
grunddaten["lognorm_ES_95"] = grunddaten.apply(lambda row: simulate_ES_lognorm(alpha=0.95,
                                                                                s=np.sqrt(np.log(1+row['Var[S]']/(row['E[S]']**2))),
                                                                                scale=np.exp(np.log(row['E[S]']) - np.log(1+row['Var[S]']/(row['E[S]']**2)) / 2)),
                                                                                axis=1)


grunddaten.to_csv('output_risikotheoretischer_ansatz.csv')

## Output
print("\nTEILAUFGABE 1")

cols = ['vnr', 'erkrankte', 'wkeit', 'E[K]', 'Var[K]']

print("\nAnzahl Daten nach Behandlungsjahr")
print("=" * 120)


for behj, row in anzahl_daten[cols].iterrows():
    print(
        f"Behj: {behj} | "
        f"vnr: {row['vnr']:,.0f}".replace(",", "'") + " | "
        f"Erkrankte: {row['erkrankte']:,.0f}".replace(",", "'") + " | "
        f"Wkeit: {row['wkeit']:,.4f}".replace(",", "'") + " | "
        f"E[K]: {row['E[K]']:,.0f}".replace(",", "'") + " | "
        f"Var[K]: {row['Var[K]']:,.4f}".replace(",", "'")
    )

print("=" * 120)



print("\nTEILAUFGABE 2")

cols = ['E[X]', 'Var[X]']

print("\nEinzelleistung nach Behandlungsjahr")
print("=" * 120)


for behj, row in d_leist[cols].iterrows():
    print(
        f"Behj: {behj} | "
        f"E[X]: {row['E[X]']:,.0f}".replace(",", "'") + " | "
        f"Var[X]: {row['Var[X]']:,.4f}".replace(",", "'")
    )

print("=" * 120)


print("\nTEILAUFGABE 3")

cols = ['E[S]', 'Var[S]', 'V[S]']

print("\nErwartungswert, Varianz und Variationskoeffizient nach Behj")
print("=" * 120)


for behj, row in grunddaten[cols].iterrows():
    print(
        f"Behj: {behj} | "
        f"E[S]: {row['E[S]']:,.0f}".replace(",", "'") + " | "
        f"Var[S]: {row['Var[S]']:,.0f}".replace(",", "'") + " | "
        f"V[S]: {row['V[S]']:,.4f}".replace(",", "'")
    )
print("=" * 120)


print("\nTEILAUFGABE 4")

print("\nGamma-Parameter nach Behandlungsjahr")
print("=" * 120)


for behj, row in grunddaten.iterrows():
    mu = row.iloc[13]
    gamma = row.iloc[12]

    print(f"Behj: {behj} | mu: {mu:,.4f} | gamma: {gamma:,.4f}")

print("=" * 120)


print("\nTEILAUFGABE 5")

cols = [
    'gamma_VaR_95', 'gamma_ES_95',
    'norm_VaR_95', 'norm_ES_95',
    'lognorm_VaR_95', 'lognorm_ES_95'
]

print("\nRisikomasse nach Behj")
print("=" * 120)

header = f"{'Behj':>6}" + "".join(f"{col:>18}" for col in cols)
print(header)
print("-" * 120)

for behj, row in grunddaten[cols].iterrows():
    values = "".join(f"{val:>18,.0f}" for val in row)
    print(f"{behj:>6}{values}")

print("=" * 120)


x = np.linspace(0,5_000_000, 10_000)

values = {}
for i, row in enumerate(grunddaten.iterrows()):
    gamma = sp.stats.gamma.pdf(x, a=grunddaten.iloc[i, 12], scale=grunddaten.iloc[i, 13])
    norm = sp.stats.norm.pdf(x, loc=grunddaten.iloc[i, 9], scale=grunddaten.iloc[i, 10]**0.5)
    lognorm = sp.stats.lognorm.pdf(x,
                                    s=np.sqrt(np.log(1+grunddaten.iloc[i, 10]/(grunddaten.iloc[i, 9]**2))),
                                    scale=np.exp(np.log(grunddaten.iloc[i, 9]) - np.log(1+grunddaten.iloc[i, 10]/(grunddaten.iloc[i, 9]**2)) / 2))
    
    values[row[0]] = {'gamma': gamma,
                      'norm': norm,
                      'lognorm': lognorm}

fig, axes = plt.subplots(4,2, figsize=(10,10))

for n, (behj, yearly_values) in enumerate(values.items()):
    i, j = n // 2, n % 2

    axes[i][j].plot(x, yearly_values['gamma'], label="Gamma")
    axes[i][j].plot(x, yearly_values['norm'], label="Normalverteilung")
    axes[i][j].plot(x, yearly_values['lognorm'], label="Log-Normalverteilung")
    axes[i][j].legend()
    axes[i][j].grid()
    axes[i][j].set_title('Behj '+ str(behj))


for n, dist in enumerate(['gamma', 'norm', 'lognorm']):
    i, j = (n+4) // 2, (n+4) % 2
    for behj in values.keys():
        axes[i][j].set_title(dist)
        axes[i][j].plot(x, values[behj][dist], label=behj)
        axes[i][j].legend(title="Behj")
        axes[i][j].grid(True)

fig.delaxes(axes[3, 1]) 

plt.show(block=True)
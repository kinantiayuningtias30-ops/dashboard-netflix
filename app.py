import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard Netflix", layout="wide")
st.title("Tren Konten dan Genre Netflix")

df = pd.read_csv("netflix_clean.csv")

# Filter
tipe = st.sidebar.multiselect("Tipe", ["Movie", "TV Show"], default=["Movie", "TV Show"])
awal, akhir = int(df.year_added.min()), int(df.year_added.max())
tahun = st.sidebar.slider("Tahun ditambahkan", awal, akhir, (awal, akhir))
semua_genre = sorted(df.listed_in.str.split(", ").explode().unique())
pilih = st.sidebar.multiselect("Genre (kosong = semua)", semua_genre)

f = df[df.type.isin(tipe) & df.year_added.between(*tahun)]
if pilih:
    f = f[f.listed_in.str.split(", ").apply(lambda x: any(g in x for g in pilih))]
if f.empty:
    st.warning("Tidak ada data untuk filter ini.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Total Judul", len(f))
b.metric("Movie", int((f.type == "Movie").sum()))
c.metric("TV Show", int((f.type == "TV Show").sum()))

def tampil(fig):
    st.plotly_chart(fig, use_container_width=True)

d = f.type.value_counts().reset_index()
tampil(px.pie(d, names="type", values="count", hole=0.5, title="Movie vs TV Show"))

d = f.groupby(["year_added", "type"]).size().reset_index(name="jumlah")
tampil(px.line(d, x="year_added", y="jumlah", color="type", markers=True, title="Konten per Tahun"))

genre = f.assign(genre=f.listed_in.str.split(", ")).explode("genre")
top = genre.genre.value_counts().head(10).reset_index()
tampil(px.bar(top, x="count", y="genre", orientation="h", title="Genre Terbanyak").update_yaxes(autorange="reversed"))

d = genre[genre.genre.isin(top.genre.head(5))].groupby(["year_added", "genre"]).size().reset_index(name="jumlah")
tampil(px.area(d, x="year_added", y="jumlah", color="genre", title="Tren 5 Genre Teratas"))

d = f.country.str.split(",").explode().str.strip()
d = d[~d.isin(["Unknown", ""])].value_counts().rename_axis("negara").reset_index(name="jumlah")
tampil(px.choropleth(d, locations="negara", locationmode="country names", color="jumlah", title="Konten per Negara"))

d = f.groupby(["rating", "type"]).size().reset_index(name="jumlah")
tampil(px.bar(d, x="rating", y="jumlah", color="type", barmode="group", title="Rating Usia"))

film = f[f.type == "Movie"]
if not film.empty:
    tampil(px.histogram(film, x="duration_num", nbins=40, title="Durasi Film (menit)"))

d = f.groupby(["month_added", "year_added"]).size().unstack(fill_value=0)
tampil(px.imshow(d, aspect="auto", title="Penambahan Konten per Bulan dan Tahun"))

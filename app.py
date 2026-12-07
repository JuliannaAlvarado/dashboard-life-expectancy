import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats 

#Carga de datos y traducción de las etiquetas al español para que sea más legible
st.set_page_config(page_title='Dashboard Expectativa de Vida en el Mundo', layout='wide')
st.title('Expectativa de vida en el mundo')
st.markdown('Este dashboard muestra un análisis de varias de las categorías presentes en la base de datos *"Expectativa de vida"* de la OMS que contiene datos desde el año 2000 hasta el año 2015.')
@st.cache_data
def cargar_datos():
    datos = pd.read_csv('Life Expectancy Data.csv')
    datos['Status'] = datos['Status'].replace({'Developed': 'Desarrollado', 'Developing': 'En desarrollo'})
    return datos

df = cargar_datos()
paleta_status = {'Desarrollado': '#1565C0', 'En desarrollo': '#F57C00'}

# Side-Bar Filtros
with st.sidebar:
    st.header('Filtros')
#Filtro por status
 
    opciones_status = ['Todos'] + list(df['Status'].unique())
    status_elegido = st.selectbox('Status del país', opciones_status)

    opciones_country = ['Todos'] + sorted(df['Country'].unique())
    country_elegido = st.selectbox('País', opciones_country)
# Filtro temporal
    year_min = int(df['Year'].min())
    year_max = int(df['Year'].max())
    rango_year = st.slider(
        'Rango de años',
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max)
    )

    st.caption('Fuente: Organización Mundial de la Salud (OMS), vía Kaggle. 193 países, periodo 2000-2015, 22 variables (20 numéricas y 2 categóricas).')

df_filtrado = df.copy()

if status_elegido != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Status'] == status_elegido]

if country_elegido != 'Todos':
    df_filtrado = df_filtrado[df_filtrado['Country'] == country_elegido]

df_filtrado = df_filtrado[
    (df_filtrado['Year'] >= rango_year[0]) &
    (df_filtrado['Year'] <= rango_year[1])

]

# Métricas generales (se muestran siempre, antes de las pestañas)
col1, col2, col3 = st.columns(3)
col1.metric('Registros', len(df_filtrado))
col2.metric('Esperanza de vida promedio', f"{df_filtrado['Life expectancy '].mean():.1f} años")
col3.metric('Desviación estándar', f"{df_filtrado['Life expectancy '].std():.2f}")

# Pestañas
tab1, tab2, tab3, tab4 = st.tabs(['Exploración de datos', 'Visualizaciones', 'Validación estadística', 'Hallazgos'])

#Dataframe para filtrar
with tab1:
    st.dataframe(df_filtrado)
#Visualizaciones
with tab2:
    st.subheader('Tendencia de la esperanza de vida en el tiempo')
#Gráfico de tendencia temporal
    tendencia = df_filtrado.groupby(['Year', 'Status'])['Life expectancy '].mean().unstack()

    fig_tendencia = plt.figure(figsize=(9, 5))
    for status in tendencia.columns:
        plt.plot(tendencia.index, tendencia[status], marker='o', label=status, color=paleta_status[status])
    plt.title('Esperanza de vida promedio por año y nivel de desarrollo')
    plt.xlabel('Año')
    plt.ylabel('Esperanza de vida promedio (años)')
    plt.legend(title='Nivel de desarrollo')
    st.pyplot(fig_tendencia)
    st.markdown('*La esperanza de vida sube de forma sostenida entre 2000 y 2015 en los países filtrados, pero cuando se comparan ambos grupos, los países en desarrollo nunca alcanzan el nivel de los desarrollados en todo el periodo.*')
#Relación entre expectativa de vida y escolarización
    st.subheader('Relación entre escolaridad y esperanza de vida')

    fig_dispersion = plt.figure(figsize=(8, 6))
    sns.scatterplot(data=df_filtrado, x='Schooling', y='Life expectancy ', hue='Status', palette=paleta_status, alpha=0.6)
    plt.title('Relación entre años de escolaridad y esperanza de vida, por nivel de desarrollo')
    plt.xlabel('Años de escolaridad')
    plt.ylabel('Esperanza de vida (años)')
    plt.legend(title='Nivel de desarrollo')
    st.pyplot(fig_dispersion)
    st.markdown('*Entre más años de escolaridad tiene un país, más alta tiende a ser su esperanza de vida. Los países desarrollados se concentran en la zona de mayor escolaridad y esperanza de vida, mientras que los países en desarrollo están más dispersos.*')
#Boxplot para evidenciar outliers
    st.subheader('Distribución de la esperanza de vida')

    fig_boxplot = plt.figure(figsize=(7, 5))
    sns.boxplot(y=df_filtrado['Life expectancy '], color='#4C72B0')
    plt.title('Distribución de la esperanza de vida y detección de valores atípicos')
    plt.ylabel('Esperanza de vida (años)')
    st.pyplot(fig_boxplot)
    st.markdown('*El diagrama de caja muestra cómo se distribuye la esperanza de vida en el grupo filtrado y señala los países que se alejan del resto.*')



    #Validación estadística
   
with tab3:   
     st.subheader('Comparación de la esperanza de vida entre países desarrollados y en desarrollo')
     st.markdown('*Esta comparación evalúa si existe una diferencia real entre países desarrollados y en desarrollo, por eso funciona mejor con el filtro de Status en "Todos". Si filtras por un solo grupo, no queda nada que comparar.*')

     desarrollados = df_filtrado.loc[df_filtrado['Status'] == 'Desarrollado', 'Life expectancy '].dropna()
     en_desarrollo = df_filtrado.loc[df_filtrado['Status'] == 'En desarrollo', 'Life expectancy '].dropna()
     if len(desarrollados) >= 2 and len(en_desarrollo) >= 2:
        t_stat, p_value = stats.ttest_ind(desarrollados, en_desarrollo)

        diferencia = desarrollados.mean() - en_desarrollo.mean()

        if p_value < 0.05:
            st.success(f'Los países desarrollados tienen, en promedio, {diferencia:.1f} años más de esperanza de vida que los países en desarrollo. Esta diferencia es demasiado grande para ser casualidad.')
        else:
            st.info('Con los datos filtrados actualmente no se puede afirmar que haya una diferencia real entre ambos grupos.')

        with st.expander('Detalle técnico'):
            st.write(f'H0: no hay diferencia en la esperanza de vida promedio entre países Desarrollados y En desarrollo. H1: sí hay una diferencia.')
            st.write(f't = {t_stat:.2f} | p-value = {p_value:.2e}')
     else:
        st.warning('Con los filtros actuales no hay datos suficientes de los dos grupos para hacer esta prueba.')

# Hallazgos
# 
# 
with tab4:
    st.subheader('Hallazgos y conclusiones')

    texto, graficos = st.columns([3, 2])

    with texto:
        st.markdown("""
#### ¿Qué analicé?

Este dataset reúne información sobre la esperanza de vida por país entre los años 2000 y 2015. Incluye datos relevantes sobre las causas y edades de muerte, la situación económica del país, el acceso a la educación, la presencia de enfermedades y otras características que pueden influir en que la población de un país viva más o menos que la de otro. Es una base de datos que clasifica cada país por año y muestra varias de estas características.

#### ¿Qué encontré?

A través de este análisis fue evidente la desigualdad estructural entre países en desarrollo y países desarrollados en términos de acceso a la educación, acceso a servicios básicos, fortaleza económica y longevidad. Los países desarrollados viven, en promedio, poco más de 12 años más que los países en desarrollo. Además, entre los países en desarrollo hay mucha diversidad: algunos tienen estándares de vida y de acceso a derechos más cercanos a los países desarrollados, mientras que otros se alejan mucho de ese nivel, ya sea porque se encuentran en condiciones de pobreza extrema o porque atravesaron, durante el período observado, catástrofes naturales o epidemias que generaron una alta mortalidad.

#### ¿Qué significa?

Los habitantes de los países desarrollados viven en la actualidad alrededor de 80 años, frente a los habitantes de los países en desarrollo, que viven en promedio entre 60 y 70 años. Los países con más años de escolaridad tienden a tener una mayor esperanza de vida, lo que sugiere que el acceso a la educación está asociado con mejores condiciones de salud y bienestar, aunque esto no significa que la educación sea la única causa de esa diferencia. Las catástrofes naturales y las epidemias también han hecho que algunos países en desarrollo tengan, en ciertos momentos, una esperanza de vida muy baja: por ejemplo, Haití en 2010, tras el terremoto, tuvo una esperanza de vida menor a los 40 años, un dato alarmante si se compara con que su promedio durante el período analizado se mantiene sobre los 60 años.

#### ¿Qué se recomendaría?

Invertir en el acceso a la educación y a los servicios básicos de salud es una de las formas más efectivas de aumentar la esperanza de vida de un país. Los países en desarrollo que más se alejan del promedio general deberían ser prioridad de atención, especialmente después de eventos como desastres naturales o epidemias, que pueden afectar drásticamente su esperanza de vida en el corto plazo. Esta base de datos es útil además para seguir explorando cómo las circunstancias históricas afectan la esperanza de vida de los países a largo plazo.
""")

    with graficos:
        st.pyplot(fig_tendencia)
        st.pyplot(fig_dispersion)

import pandas as pd
import streamlit as st
import plotly.express as px

@st.cache_data   #for fast processing, used to store the result of function, so that Streamlit doesn't have to execute the same functon repeatedly
def load_data():
    df=pd.read_csv("netflix_titles.csv")
    df["date_added"]=pd.to_datetime(df["date_added"],errors="coerce")  #coerce is to fill null values as NaN
    df["year_added"]=df["date_added"].dt.year
    return df

#df["date_added"]: Selects the date column.
# .dt: Accessor used to perform datetime-related operations on a Pandas Series.
# .year: Extracts the year from each date.
# df["year_added"]: Creates a new column to store those extracted years.

df=load_data()
st.set_page_config("Netflix DashBoard",layout="wide")
st.header("Netflix DashBoard")

st.sidebar.header("DashBoard Filters")


type_filter=st.sidebar.multiselect("Select Content Type", options=df["type"].dropna().unique(),default=df["type"].dropna().unique())

cnt_filter=st.sidebar.multiselect("Select Country",options=df["country"].str.split(",").explode().dropna().unique())

rating_filter=st.sidebar.multiselect("Select Rating",options=df["rating"].dropna().unique())

year_filter=st.sidebar.slider("Select Release Year",int(df["release_year"].min()),int(df["release_year"].max()),(2000,2020))

# @st.cache_data is a decorator provided by Streamlit that caches (temporarily stores) the result returned by a function.
# Its main purpose is to avoid repeatedly performing expensive operations, such as:
# - Reading large CSV files.
# - Processing datasets.
# - Performing calculations.
# - Fetching data from APIs.



# To filter df according to what choose

filtered_df=df[df["type"].isin(type_filter)]
if cnt_filter:
    filtered_df=filtered_df[filtered_df["country"].isin(cnt_filter)]
if rating_filter:
    filtered_df = filtered_df[filtered_df["rating"].isin(rating_filter)]
if year_filter:
    filtered_df=filtered_df[(filtered_df["release_year"]>=year_filter[0])
    & (filtered_df["release_year"]<=year_filter[1])]


st.subheader("Key Metrics")
col1,col2,col3,col4=st.columns(4)
totcon=len(filtered_df) #Total content
totmov=len(filtered_df[filtered_df["type"]=="Movie"])
tottvshow=len(filtered_df[filtered_df["type"]=="TV Show"])
totcnt=len(filtered_df["country"].str.split(",").explode().dropna().unique())

# To show total no. of content, movies, tvshows, countries
col1.metric("Total Content",totcon)
col2.metric("Total Movies",totmov)
col3.metric("Total TV Shows",tottvshow)
col4.metric("Total Countries",totcnt)
st.divider()

col1,col2=st.columns(2)
with col1:
    st.subheader("Movies vs TV Shows")
    t=filtered_df["type"].value_counts()
    fig = px.pie(values=t.values, names=t.index,
                 color_discrete_sequence=px.colors.sequential.Reds)
    st.plotly_chart(fig, width="stretch")
with col2:
    st.subheader("Content Added Over Years")
    t = filtered_df["year_added"].value_counts().sort_index()    #.value_counts() counts how many times each year appears.
    fig = px.line(x=t.index, y=t.values, markers=True)
    fig.update_layout(xaxis_title="Year", yaxis_title="Titles Added")
    st.plotly_chart(fig, width="stretch")

st.divider()
st.subheader("Top Genres")
genres=filtered_df["listed_in"].str.split(",").explode().value_counts().head(10)
fig=px.bar(x=genres.index,y=genres.values,
               color=genres.values, color_continuous_scale="Reds")
fig.update_layout(xaxis_title="Genre", yaxis_title="Count")

col1,col2=st.columns(2)
with col1:
    st.subheader("Top Countries Producing Content")
    cnt_counts=filtered_df["country"].str.split(",").explode().value_counts().head(10)
    fig=px.bar(x=cnt_counts.values,y=cnt_counts.index,orientation="h",
            color=cnt_counts.values, color_continuous_scale="Reds"
               )
    fig.update_layout(xaxis_title="Count",yaxis_title="Country")
    st.plotly_chart(fig,width="stretch")
with col2:
    st.subheader("Rating Distribution")
    rating_counts=filtered_df["rating"].value_counts()
    fig=px.bar(x=rating_counts.index,y=rating_counts.values,
               color=rating_counts.values, color_continuous_scale="Reds")
    fig.update_layout(xaxis_title="Rating", yaxis_title="Count")
    st.plotly_chart(fig, width="stretch")
st.divider()

st.subheader("Top Genres")
genres=filtered_df["listed_in"].str.split(",").explode().value_counts().head(10)
fig=px.bar(x=genres.index,y=genres.values,
               color=genres.values, color_continuous_scale="Reds") #color=genres.values Meaning: Uses the values (counts) in genres to determine the colour intensity of each bar.
fig.update_layout(xaxis_title="Genre", yaxis_title="Count")
st.plotly_chart(fig, width="stretch")
st.divider()

st.subheader("Global Distribution Of Content")
cnt_count=filtered_df["country"].str.split(",").explode().value_counts().reset_index()
cnt_count.columns = ['country','count']   #'country' → Name of the first column, 'count' → Name of the second column.
fig = px.choropleth(cnt_count,locations="country",locationmode="country names",
    color="count",color_continuous_scale="Reds")
# locations="country"	Uses the country column to identify map locations.
# locationmode="country names"	Tells Plotly that locations contain country names.
# color="count"	Determines each country's colour based on its title count.
st.plotly_chart(fig, width="stretch")
st.divider()

st.subheader("Dataset Preview")
srcstr=st.text_input("Search Title")
if srcstr:
    filtered_df = filtered_df[filtered_df['title'].str.contains(srcstr, case=False)]
st.dataframe(filtered_df.head(100))
# filtered_df['title']	Selects the title column.
# .str.contains(srcstr) Checks which titles contain the searched text.
# case=False	Makes the search case-insensitive.
# filtered_df[...]	Keeps only matching rows.

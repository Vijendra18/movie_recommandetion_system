import streamlit as st
import requests
url = "https://api.themoviedb.org/3/movie/550?api_key=e337ee25dd65fb909f6b32be120db5fd"

response = requests.get(url, timeout=10)

print(response.status_code)
print(response.text)

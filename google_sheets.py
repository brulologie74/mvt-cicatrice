import streamlit as st
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

# ==========================================
# CONNEXION
# ==========================================
def get_client():
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_info( st.secrets["gcp_service_account"], scopes=scope )

    return gspread.authorize(creds)

def load_sheet(name_sheet):
    client = get_client()
    sheet = client.open( name_sheet ).sheet1
    return sheet
    
def load_df(spreadsheet_name):
    sheet = load_sheet(spreadsheet_name)
    values = sheet.get_all_values(value_render_option="UNFORMATTED_VALUE",
                                  date_time_render_option="FORMATTED_STRING")
    header, rows = values[0], values[1:]
    rows = [r + [""] * (len(header) - len(r)) for r in rows]   # lignes complètes
    return pd.DataFrame(rows, columns=header) 
 
def append_row( sheet_name, row):
#    sheet = load_sheet(sheet_name)
#    sheet.append_row( row ) 
    try:
        sheet = load_sheet(sheet_name)

        print("Ajout dans :", sheet_name)
        print("Ligne :", row)

        sheet.append_row(row)

        print("Ajout OK")

        # Vérification immédiate
        last_row = sheet.row_values(sheet.row_count)
        print("Dernière ligne :", last_row)

    except Exception as e:
        print("ERREUR :", e)    
    
    
def delete_row( sheet_name, row_number):
    sheet = load_sheet(sheet_name)
    sheet.delete_rows(   row_number )    
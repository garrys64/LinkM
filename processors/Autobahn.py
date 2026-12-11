# =========================================================
#
# PROCESSOR Autobahn
# 
# =========================================================

from processors.BaseProcessor import BaseProcessor
import streamlit as st
import io
import pandas as pd


class Autobahn(BaseProcessor):

    name = "Autobahn Processor"

    def render_ui(self):

        Datendatei = st.file_uploader("Datendateien",accept_multiple_files=True, type=["xlsx","xls"])
        
        return {
            "Datendatei": Datendatei,
        }

    def process(self, data):
    
        # LAND -> PREIS_PER_SMS        
        target_dict = {
            'DE': 0.071,
        }
        REST_PREIS = 0.10
    
        Datendatei = data["Datendatei"]
                                   
        # Собираем все файлы в один   
        col = "D"    
        colС = "С"        
        dfs = []
        
        for f in Datendatei:
            df_Datendatei = pd.read_excel(f, sheet_name=None, usecols="C,D", header=None, engine="calamine" )
            for sheet_name, df in df_Datendatei.items():
                df.columns = ["colС", "col"]
                df.dropna(subset=["colС"], inplace=True) #пропускаем пустые
                df = df.iloc[1:]                         #пропускаем заголовок
                dfs.append(df)
                 
         
        df_total = pd.concat(dfs, ignore_index=True)
        
        # Считаем SMS_COUNT по каждому LAND
        counts = df_total["col"].value_counts().reindex(target_dict.keys(), fill_value=0)

        # Собираем итоговую таблицу
        result = pd.DataFrame({
            'LAND': counts.index,
            'SMS_COUNT': counts.values,
            'PREIS_PER_SMS': [target_dict[v] for v in counts.index],
        })

        result['SUMME'] = result['SMS_COUNT'] * result['PREIS_PER_SMS']        
        rest_value = len(df_total) - result['SMS_COUNT'].sum()       
        result.loc[len(result)] = {'LAND': 'Rest', 'SMS_COUNT': rest_value, 'PREIS_PER_SMS': REST_PREIS, 'SUMME': rest_value * REST_PREIS}
        result.loc[len(result)] = {'LAND': 'TOTAL', 'SMS_COUNT': result['SMS_COUNT'].sum(), 'PREIS_PER_SMS': '', 'SUMME': result['SUMME'].sum()}
        
    
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            result.to_excel(writer, index=False, sheet_name='Sheet1')
       
        buffer.seek(0)
        data = {"df": buffer,"filename":  f"result_Autobahn2.xlsx", "mime": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
        

        return data

